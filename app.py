import streamlit as st
import pandas as pd
from typing import List

from src.clients.gamma import fetch_markets
from src.core.filters import standardize_market, filter_candidates
from src.core.select_focus import select_top_markets
from src.core.models import MarketRecord

st.set_page_config(page_title="Polymarket Dashboard", layout="wide")

st.title("Polymarket Onboarding Task: Market Explorer")

# --- 1. Data Fetching ---
@st.cache_data(ttl=60)
def load_data():
    with st.spinner("Fetching markets from Gamma API..."):
        # Fetching enough pages to likely find active markets
        raw_markets = fetch_markets(limit=100, max_pages=10)
        records = [standardize_market(m) for m in raw_markets]
    return records

if st.button("Refresh Data"):
    load_data.clear()

markets = load_data()
st.info(f"Loaded {len(markets)} markets total.")


# --- 2. Candidate Market Table ---
st.subheader("1. Candidate Markets")

# Filter Button
filter_active = st.checkbox("Filter Valid Candidates (Active, Price Exists, etc.)")

# Convert to DataFrame for display
df = pd.DataFrame([vars(m) for m in markets])

# Select columns to display
cols = [
    "category", "question", "endDate", "hours_to_close", 
    "yes_price", "no_price", "id", "active", "closed", "invalid_reason"
]
# reorder if columns exist
display_cols = [c for c in cols if c in df.columns]

display_df = df[display_cols].copy()

if filter_active:
    # Logic: Filter rows where price is valid (not NaN) and invalid_reason is None
    # Actually the requirement says: "active, closed=false, valid Yes/No"
    # The requirement B says "Filter Candidates ... 48h ... enableOrderBook".
    # But section D.2 says: "Button: filter out yes_price/no_price empty / non-numeric / parse failed"
    # I will strictly follow D.2 for the UI button, but maybe use the robust 'filter_candidates' for the Focus section.
    
    # Simple UI Filter as per D.2:
    # Filter out empty prices or invalid reason
    condition = (
        display_df["yes_price"].notnull() & 
        display_df["no_price"].notnull() & 
        display_df["invalid_reason"].isnull()
    )
    display_df = display_df[condition]

st.dataframe(display_df, use_container_width=True)


# --- 3. Focus Section ---
st.subheader("2. Focus = 2 (Crypto + Sports)")
st.write("Automatically selecting 1 Crypto and 1 Sports market closing within 48h.")

# We must use the STRICT candidates for selection as per Logic B + C
# Logic B is implemented in src.core.filters.filter_candidates
strict_candidates = filter_candidates(markets)

crypto_market, sports_market = select_top_markets(strict_candidates)

col1, col2 = st.columns(2)

def render_market_card(container, title, market: MarketRecord):
    container.markdown(f"### {title}")
    if not market:
        container.warning("No matching market found within 48h window.")
        return
        
    container.info(f"**Category:** {market.category}")
    container.write(f"**Question:** {market.question}")
    container.write(f"**Closes in:** {market.hours_to_close:.2f} hours")
    
    c1, c2 = container.columns(2)
    c1.metric("YES", f"{market.yes_price:.2f}" if market.yes_price is not None else "N/A")
    c2.metric("NO", f"{market.no_price:.2f}" if market.no_price is not None else "N/A")
    
    container.text(f"ID: {market.id}")

with col1:
    render_market_card(st, "Crypto Focus", crypto_market)

with col2:
    render_market_card(st, "Sports Focus", sports_market)

st.divider()
st.caption("Polymarket Onboarding Task v1")
