from pathlib import Path

from sqlalchemy import create_engine, text

from build_dim_date import build_dim_date
from build_dim_customer import build_dim_customer
from build_dim_product import build_dim_product
from build_dim_seller import build_dim_seller
from build_fact_order_items import build_fact_order_items
from build_fact_reviews import build_fact_reviews
from build_fact_payments import build_fact_payments

path = '../Data/raw/'

DB_URL = 'postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/postgres'
engine = create_engine(DB_URL)

tables = {
    'dim_date': build_dim_date(path),
    'dim_customer': build_dim_customer(path),
    'dim_product': build_dim_product(path),
    'dim_seller': build_dim_seller(path),
    'fact_order_items': build_fact_order_items(path),
    'fact_reviews': build_fact_reviews(path),
    'fact_payments': build_fact_payments(path),
}

# Drop old tables first so the keys added below never clash with a previous run
with engine.begin() as conn:
    for table_name in tables:
        conn.execute(text(f'DROP TABLE IF EXISTS "{table_name}" CASCADE'))

for table_name, df in tables.items():
    df.to_sql(table_name, engine, if_exists='fail', index=False)
    print(f"{table_name} loaded successfully! ({df.shape[0]} rows)")

# pandas creates tables without keys, so add the PKs and FKs afterwards
constraints_sql = (Path(__file__).parent.parent / 'sql' / 'add_constraints.sql').read_text()
with engine.begin() as conn:
    conn.exec_driver_sql(constraints_sql)
print("Primary keys and foreign keys added")

print("\nAll tables loaded to PostgreSQL")
