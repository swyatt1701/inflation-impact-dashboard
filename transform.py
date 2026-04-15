import pandas as pd

def transform(df):
    # Convert period to timestamp for easier handling
    # This is now hanndled directly in the raw variable assignmenmt
    # df['date'] = df['date'].dt.to_timestamp()

    # Calculate year-over-year inflation from raw CPI
    # pct_change(12) compares each month to the same month one year prior
    df['inflation_yoy'] = df['cpi'].pct_change(12) * 100

    # Calculate real return: what you actually earned after inflation
    # For each rate series, real return = nominal rate - inflation
    df['real_return_fed_funds'] = df['fed_funds_rate'] - df['inflation_yoy']
    df['real_return_cd']        = df['cd_6month'] - df['inflation_yoy']
    df['real_return_treasury']  = df['treasury_10yr'] - df['inflation_yoy']

    # Round everything to 4 decimal places — no false precision
    numeric_cols = df.select_dtypes(include='number').columns
    df[numeric_cols] = df[numeric_cols].round(4)

    print(f"Transform complete. Shape: {df.shape}")
    print(f"\nSample of derived columns:")
    print(df[['date','fed_funds_rate','inflation_yoy',
              'real_return_fed_funds']].dropna().head(10))

    return df

if __name__ == '__main__':
    raw = pd.read_csv('raw_data.csv', parse_dates=['date'])
    transformed = transform(raw)
    transformed.to_csv('transformed_data.csv', index=False)
    print("\nSaved to transformed_data.csv")

