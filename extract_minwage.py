import os
import pandas as pd
from fredapi import Fred
from dotenv import load_dotenv

load_dotenv()
fred = Fred(api_key=os.getenv('FRED_API_KEY'))

# All 50 states + DC, state abbreviations mapped to full names
STATES = {
    'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas',
    'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware',
    'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho',
    'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas',
    'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland',
    'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi',
    'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
    'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York',
    'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma',
    'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina',
    'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah',
    'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia',
    'WI': 'Wisconsin', 'WY': 'Wyoming', 'DC': 'District of Columbia'
}

def extract_federal():
    """Pull federal minimum wage series."""
    print("Pulling federal minimum wage...")
    data = fred.get_series('FEDMINNFRWG')
    df = data.reset_index()
    df.columns = ['date', 'min_wage']
    df['state'] = 'Federal'
    df['state_code'] = 'US'
    df['date'] = pd.to_datetime(df['date'])
    return df

def extract_states():
    """Pull state minimum wage series for all states."""
    frames = []
    missing = []

    for code, name in STATES.items():
        series_id = f'STTMINWG{code}'
        try:
            data = fred.get_series(series_id)
            df = data.reset_index()
            df.columns = ['date', 'min_wage']
            df['state'] = name
            df['state_code'] = code
            df['date'] = pd.to_datetime(df['date'])
            frames.append(df)
            print(f"  ✓ {name}")
        except Exception:
            missing.append(name)
            print(f"  ✗ {name} — no series found")

    if missing:
        print(f"\nMissing states: {missing}")

    return pd.concat(frames, ignore_index=True)

if __name__ == '__main__':
    federal = extract_federal()
    states = extract_states()

    combined = pd.concat([federal, states], ignore_index=True)
    combined = combined.sort_values(['state_code', 'date']).reset_index(drop=True)

    print(f"\nExtraction complete.")
    print(f"Total rows: {len(combined)}")
    print(f"States/entities: {combined['state_code'].nunique()}")
    print(f"\nSample:")
    print(combined.head(10))

    combined.to_csv('raw_minwage.csv', index=False)
    print("\nSaved to raw_minwage.csv")
