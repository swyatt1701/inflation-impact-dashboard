# Inflation's Impact on American Workers

An interactive data dashboard exploring two questions:

1. **Has keeping money in the bank been a successful wealth growth tool?**  
   Analyzing real returns on savings after inflation using federal funds rate and CPI data, 1954–2026.

2. **Has minimum wage kept pace with inflation?**  
   Tracking the real purchasing power of federal and state minimum wages, 1938–2026.

## Live Dashboard
[View on Streamlit Community Cloud](https://inflation-impact-dashboard.streamlit.app/)

## Key Findings
- The average real return on savings across the full dataset is just 1.03%, with nearly 30% of all months showing negative real returns.
- The worst period for savers was 2021–2022, when inflation exceeded 8% while the fed funds rate sat near zero — a real return of -8.37% in March 2022.
- Federal minimum wage peaked in real purchasing power in 1969. Today's $7.25 represents a 49.2% decline in real value from that peak.
- The federal minimum wage has been frozen since 2009 — the longest freeze in its history.

## Data Sources
- Federal Reserve Economic Data (FRED), St. Louis Fed
- U.S. Department of Labor via FRED
- Bureau of Labor Statistics CPI via FRED

## Tech Stack
- **Python** — data extraction, transformation, loading
- **PostgreSQL (Neon)** — cloud database
- **Streamlit** — interactive dashboard
- **Plotly** — visualizations
- **fredapi** — FRED API client

## Project Structure
- `extract.py` — pulls interest rate and CPI data from FRED
- `extract_minwage.py` — pulls federal and state minimum wage data from FRED
- `transform.py` — calculates inflation and real returns
- `transform_minwage.py` — backfills historical federal rate for all states
- `load.py` / `load_minwage.py` — loads data into PostgreSQL
- `migrate_to_neon.py` — migrates local database to Neon cloud
- `dashboard.py` — Streamlit dashboard

## Setup
1. Clone the repository
2. Create a virtual environment: `python3 -m venv .venv && source .venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Create a `.env` file with your `FRED_API_KEY` and `NEON_URL`
5. Run the ETL pipeline in order: extract → transform → load
6. Launch dashboard: `streamlit run dashboard.py`
