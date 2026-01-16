import requests
import time
from typing import List, Dict, Any

GAMMA_API_URL = "https://gamma-api.polymarket.com/markets"

from datetime import datetime, timezone

def fetch_markets(limit: int = 100, max_pages: int = 5) -> List[Dict[str, Any]]:
    """
    Fetches markets from Gamma API with pagination.
    
    Args:
        limit: items per page
        max_pages: maximum number of pages to fetch to avoid infinite loops
        
    Returns:
        List of raw market dictionaries
    """
    all_markets = []
    offset = 0
    
    # ISO string for now (UTC)
    now_iso = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    for _ in range(max_pages):
        try:
            params = {
                "limit": limit,
                "offset": offset,
                "active": "true",
                "closed": "false",
                "end_date_min": now_iso,
                "order": "endDate",
                "ascending": "true"
            }
            response = requests.get(GAMMA_API_URL, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if not isinstance(data, list) or not data:
                break
                
            all_markets.extend(data)
            
            if len(data) < limit:
                break
                
            offset += limit
            time.sleep(0.2) # Rate limit politeness
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching markets: {e}")
            break
            
    return all_markets
