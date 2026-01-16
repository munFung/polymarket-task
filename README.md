# Polymarket Task

A Python application to fetch Polymarket data, filter, and display it on a Streamlit dashboard.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

## Logic

- Fetches markets from Gamma API.
- Standardizes data into `MarketRecord` objects.
- Filters for active, orderbook-enabled, binary markets closing within 48h.
- Selects 1 Crypto and 1 Sports market for the "Focus" section.
