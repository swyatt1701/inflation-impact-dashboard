import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import numpy as np

def get_connection():
    return psycopg2.connect(
        dbname='fed_returns',
        user='azazel',
        password='Swccgcards2!',
        host='localhost'
    )

def create_table(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS monthly_metrics (
                date                    DATE PRIMARY KEY,
                fed_funds_rate          NUMERIC,
                cpi                     NUMERIC,
                cd_6month               NUMERIC,
                cd_6month_fdic          NUMERIC,
                treasury_10yr           NUMERIC,
                savings_rate            NUMERIC,
                inflation_yoy           NUMERIC,
                real_return_fed_funds   NUMERIC,
                real_return_cd          NUMERIC,
                real_return_treasury    NUMERIC
            );
        """)
        conn.commit()
        print("Table created or already exists.")

def load_data(conn, df):
    # Replace NaN with None so psycopg2 inserts NULL correctly
    #    df = df.where(pd.notnull(df), None)
    df = df.replace([np.nan, float('inf'), float('-inf')], None)

    records = list(df.itertuples(index=False, name=None))
    
    with conn.cursor() as cur:
        execute_values(cur, """
            INSERT INTO monthly_metrics VALUES %s
            ON CONFLICT (date) DO NOTHING;
        """, records)
        conn.commit()
    print(f"Loaded {len(records)} records into monthly_metrics.")

if __name__ == '__main__':
    df = pd.read_csv('transformed_data.csv', parse_dates=['date'])
    conn = get_connection()
    create_table(conn)
    load_data(conn, df)
    conn.close()
    print("Done.")

