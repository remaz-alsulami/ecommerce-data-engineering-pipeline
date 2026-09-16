from sqlalchemy import create_engine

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

for table_name, df in tables.items():
    df.to_sql(table_name, engine, if_exists='replace', index=False)
    print(f"{table_name} loaded successfully! ({df.shape[0]} rows)")

print("\nAll tables loaded to PostgreSQL")
