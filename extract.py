import os
import pandas as pd
from fredapi import Fred
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()
fred = Fred(api_key=os.getenv('FRED_API_KEY'))


# FRED serried codes and human readable names

SERIES = {
    'fed_funds_rate': 'FEDFUNDS',
    'cpi':            'CPIAUCSL',
    'cd_6month':      'CD6M',
    'cd_6month_fdic': 'TY6MCD',
    'treasury_10yr':  'GS10',
    'savings_rate':   'SNDR',
}


def extract_series(name, series_id):
    """Pull a single series from FRED and return as a labeled DataFrame."""
    print(f"Pulling {name} ({series_id})...")
    data = fred.get_series(series_id)
    df = data.reset_index()
    df.columns = ['date', name]
    df['date'] = pd.to_datetime(df['date']).dt.to_period('M')
    return df

def extract_all():
    """Pull all series and merge into a single monthly DataFrame."""
    frames = []
    for name, series_id in SERIES.items():
        df = extract_series(name, series_id)
        frames.append(df)
    
    # Merge all series on date
    combined = frames[0]
    for df in frames[1:]:
        combined = combined.merge(df, on='date', how='outer')
    
    combined = combined.sort_values('date').reset_index(drop=True)
    print(f"\nExtraction complete. {len(combined)} months of data.")
    print(f"Date range: {combined['date'].min()} to {combined['date'].max()}")
    print(f"\nNull counts per column:")
    print(combined.isnull().sum())
    
    return combined

if __name__ == '__main__':
    df = extract_all()
    print(df.head(10))
    df.to_csv('raw_data.csv', index=False)
    print("\nSaved to raw_data.csv")


