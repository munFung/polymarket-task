import json
from typing import Any, List, Optional

def safe_parse_json_list(data: Any) -> Optional[List]:
    """
    Parses a field that might be a JSON string or a list.
    Returns a list if successful, None otherwise.
    """
    if data is None:
        return None
    
    if isinstance(data, list):
        return data
    
    if isinstance(data, str):
        try:
            parsed = json.loads(data)
            if isinstance(parsed, list):
                return parsed
        except (json.JSONDecodeError, TypeError):
            pass
            
    return None

def parse_float_price(price: Any) -> Optional[float]:
    """Safely parses a price to float."""
    if price is None:
        return None
    try:
        return float(price)
    except (ValueError, TypeError):
        return None
