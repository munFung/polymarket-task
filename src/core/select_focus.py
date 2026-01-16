from typing import List, Tuple, Optional
from src.core.models import MarketRecord

def select_top_markets(candidates: List[MarketRecord]) -> Tuple[Optional[MarketRecord], Optional[MarketRecord]]:
    """
    Selects 1 Crypto and 1 Sports market from candidates.
    Returns (crypto_market, sports_market)
    """
    crypto_market = None
    sports_market = None
    
    # Sort by time closing soonest priority? Or popularity?
    # Data doesn't have volume easily available in this basic endpoint unless we fetch more.
    # We'll pick the ones closing soonest within the 48h window as 'urgent' focus.
    
    sorted_candidates = sorted(candidates, key=lambda x: x.hours_to_close if x.hours_to_close else 999)
    
    for m in sorted_candidates:
        # Search in category, question, and slug for keywords
        text_fields = [m.category, m.question, m.slug]
        text = " ".join([str(t).lower() for t in text_fields if t])
        
        # Crypto Check
        if not crypto_market:
            # Keywords for crypto
            if "crypto" in text or "bitcoin" in text or "ethereum" in text or "solana" in text or "btc" in text or "eth" in text:
                crypto_market = m
        
        # Sports Check
        if not sports_market:
            # Keywords for sports
            if "sports" in text or "soccer" in text or "football" in text or "nba" in text or "nfl" in text or "tennis" in text or "premier league" in text:
                sports_market = m
                
        if crypto_market and sports_market:
            break
            
    return crypto_market, sports_market
