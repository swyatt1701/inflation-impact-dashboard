import pandas as pd
import numpy as np

FEDERAL_DEFAULT_STATES = {
    'AL': 'Alabama',
    'LA': 'Louisiana',
    'MS': 'Mississippi',
    'SC': 'South Carolina',
    'TN': 'Tennessee'
}

def transform(df):
    federal = df[df['state_code'] == 'US'].copy()

    # Mark federal row
    df['uses_federal_rate'] = False
    df.loc[df['state_code'] == 'US', 'uses_federal_rate'] = True

    # Fill completely missing states with full federal history
    fill_frames = []
    for code, name in FEDERAL_DEFAULT_STATES.items():
        state_df = federal.copy()
        state_df['state'] = name
        state_df['state_code'] = code
        state_df['uses_federal_rate'] = True
        fill_frames.append(state_df)

    # For all other states, backfill pre-1968 with federal rate
    all_state_codes = df[df['state_code'] != 'US']['state_code'].unique()
    default_codes = set(FEDERAL_DEFAULT_STATES.keys())

    for code in all_state_codes:
        if code in default_codes:
            continue

        state_rows = df[df['state_code'] == code]
        earliest = state_rows['date'].min()

        # Get federal rows before this state's earliest date
        pre_rows = federal[federal['date'] < earliest].copy()

        if len(pre_rows) == 0:
            continue

        # Get state name from existing data
        state_name = state_rows['state'].iloc[0]
        pre_rows['state'] = state_name
        pre_rows['state_code'] = code
        pre_rows['uses_federal_rate'] = True
        fill_frames.append(pre_rows)

    combined = pd.concat([df] + fill_frames, ignore_index=True)
    combined = combined.sort_values(['state_code', 'date']).reset_index(drop=True)

    # Drop duplicates just in case any dates overlap
    combined = combined.drop_duplicates(subset=['date', 'state_code'], keep='first')

    print(f"Transform complete.")
    print(f"Total rows: {len(combined)}")
    print(f"States/entities: {combined['state_code'].nunique()}")
    print(f"\nSample - Alaska pre-1968 backfill:")
    print(combined[combined['state_code'] == 'AK'].head(5))

    return combined

if __name__ == '__main__':
    df = pd.read_csv('raw_minwage.csv', parse_dates=['date'])
    transformed = transform(df)
    transformed.to_csv('transformed_minwage.csv', index=False)
    print("\nSaved to transformed_minwage.csv")
