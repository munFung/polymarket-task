from dataclasses import dataclass
from typing import Optional, List

@dataclass
class MarketRecord:
    id: str
    question: Optional[str] = None
    category: Optional[str] = None
    endDate: Optional[str] = None
    hours_to_close: Optional[float] = None
    enableOrderBook: bool = False
    active: bool = False
    closed: bool = False
    yes_token_id: Optional[str] = None
    no_token_id: Optional[str] = None
    yes_price: Optional[float] = None
    no_price: Optional[float] = None
    invalid_reason: Optional[str] = None
    slug: Optional[str] = None
