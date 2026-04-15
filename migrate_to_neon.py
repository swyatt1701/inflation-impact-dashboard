import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

# Local connection
local_engine = create_engine(
    f"postgresql+psycopg2://azazel:{os.getenv('DB_PASSWORD')}@localhost/fed_returns"
)

# Neon connection — add this to your .env file as NEON_URL
neon_engine = create_engine(os.getenv('NEON_URL'))

def migrate_table(table_name):
    print(f"Migrating {table_name}...")
    df = pd.read_sql(f"SELECT * FROM {table_name}", local_engine)
    df.to_sql(
        table_name,
        neon_engine,
        if_exists='replace',
        index=False
    )
    print(f"  Done. {len(df)} rows migrated.")

if __name__ == '__main__':
    migrate_table('monthly_metrics')
    migrate_table('state_minimum_wage')
    print("\nMigration complete.")
