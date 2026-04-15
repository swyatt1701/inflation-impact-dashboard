import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

engine = create_engine(
    f"postgresql+psycopg2://azazel:{os.getenv('DB_PASSWORD')}@localhost/fed_returns"
)

def load_data():
    df = pd.read_csv('transformed_minwage.csv', parse_dates=['date'])
    df = df.replace([np.nan, float('inf'), float('-inf')], None)

    df.to_sql(
        'state_minimum_wage',
        engine,
        if_exists='append',
        index=False,
        method='multi'
    )
    print(f"Loaded {len(df)} records into state_minimum_wage.")

if __name__ == '__main__':
    load_data()
