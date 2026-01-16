from datetime import datetime, timezone
import dateutil.parser
from typing import List, Optional
from src.core.models import MarketRecord
from src.core.parse import safe_parse_json_list, parse_float_price

def standardize_market(raw: dict) -> MarketRecord:
    """Converts raw API dict to MarketRecord."""
    
    # Parse helpers
    outcomes = safe_parse_json_list(raw.get("outcomes"))
    outcome_prices = safe_parse_json_list(raw.get("outcomePrices"))
    clob_token_ids = safe_parse_json_list(raw.get("clobTokenIds"))
    
    # Defaults
    yes_price = None
    no_price = None
    yes_token_id = None
    no_token_id = None
    invalid_reason = None
    
    # Validate Binary
    if not outcomes or len(outcomes) != 2:
        invalid_reason = "Outcomes not binary or parsing failed"
    elif outcomes != ["Yes", "No"] and outcomes != ["No", "Yes"]:
         pass
    
    # Extract Prices if binary
    if not invalid_reason and outcome_prices and len(outcome_prices) == 2:
        
        try:
            for idx, label in enumerate(outcomes):
                if label == "Yes":
                    yes_price = parse_float_price(outcome_prices[idx])
                elif label == "No":
                    no_price = parse_float_price(outcome_prices[idx])
        except Exception:
            invalid_reason = "Price parsing error"
            
    # Extract Token IDs
    if not invalid_reason and clob_token_ids and len(clob_token_ids) == 2:
        if outcomes:
             for idx, label in enumerate(outcomes):
                if label == "Yes":
                    yes_token_id = clob_token_ids[idx]
                elif label == "No":
                    no_token_id = clob_token_ids[idx]
    
    # Time Calc
    end_date_str = raw.get("endDate")
    hours_to_close = None
    if end_date_str:
        try:
            # Handle ISO format
            end_dt = dateutil.parser.isoparse(end_date_str)
            if end_dt.tzinfo is None:
                end_dt = end_dt.replace(tzinfo=timezone.utc)
            
            now = datetime.now(timezone.utc)
            diff = end_dt - now
            hours_to_close = diff.total_seconds() / 3600.0
        except Exception:
            pass

    return MarketRecord(
        id=str(raw.get("id")),
        question=raw.get("question"),
        category=raw.get("category"),
        endDate=end_date_str,
        hours_to_close=hours_to_close,
        enableOrderBook=bool(raw.get("enableOrderBook")),
        active=bool(raw.get("active")),
        closed=bool(raw.get("closed")),
        yes_token_id=yes_token_id,
        no_token_id=no_token_id,
        yes_price=yes_price,
        no_price=no_price,
        invalid_reason=invalid_reason,
        slug=raw.get("slug")
    )

def filter_candidates(markets: List[MarketRecord]) -> List[MarketRecord]:
    """
    Filters per requirements:
    1. enableOrderBook == true
    2. active == true and closed == false
    3. 0 < time_to_end <= 48h
    4. Valid YES/NO token ids
    """
    candidates = []
    for m in markets:
        # Basic status
        if not m.enableOrderBook:
            continue
        if not m.active:
            continue
        if m.closed:
            continue
            
        # Time
        if m.hours_to_close is None or m.hours_to_close <= 0 or m.hours_to_close > 48:
            continue
            
        # Valid Tokens (Yes/No identified)
        if not m.yes_token_id or not m.no_token_id:
            continue
            
        candidates.append(m)
    return candidates
