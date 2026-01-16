import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.clients.gamma import fetch_markets
from src.core.filters import standardize_market, filter_candidates
from src.core.select_focus import select_top_markets

def main():
    print("1. Fetching markets...")
    raw_markets = fetch_markets(limit=100, max_pages=10)
    print(f"   Fetched {len(raw_markets)} raw markets.")
    if raw_markets:
        with open("debug.txt", "w") as f:
            f.write(str(list(raw_markets[0].keys())) + "\n")
            f.write(str(raw_markets[0]) + "\n")
    
    print("2. Standardizing...")
    records = [standardize_market(m) for m in raw_markets]
    print(f"   Standardized {len(records)} records.")
    
    print("3. Filtering Candidates...")
    candidates = filter_candidates(records)
    print(f"   Found {len(candidates)} valid candidates (OrderBook=T, Active, <48h).")
    
    if candidates:
        print(f"   Sample Candidate: {candidates[0].question} (Ends in {candidates[0].hours_to_close:.1f}h)")
        cats = set([c.category for c in candidates if c.category])
        print(f"   Categories found: {list(cats)[:10]}")
    else:
        print("   WARNING: No candidates found. This might be due to market conditions or strict filters.")
        # Debugging: show why some failed
        if records:
            print("   Debugging first record failure:")
            r = records[0]
            print(f"     ID: {r.id}")
            print(f"     Active: {r.active}")
            print(f"     Closed: {r.closed}")
            print(f"     EnableOrderBook: {r.enableOrderBook}")
            print(f"     Hours to close: {r.hours_to_close}")
            print(f"     Valid Tokens: {r.yes_token_id is not None}")
            
    print("4. Selecting Focus Markets...")
    crypto, sports = select_top_markets(candidates)
    
    if crypto:
        print(f"   [CRYPTO] {crypto.question} (Category: {crypto.category})")
    else:
        print("   [CRYPTO] No matching market found.")
        
    if sports:
        print(f"   [SPORTS] {sports.question} (Category: {sports.category})")
    else:
        print("   [SPORTS] No matching market found.")

if __name__ == "__main__":
    main()
