# E-Commerce Data Engineering Pipeline

An end-to-end data pipeline built on the Olist Brazilian E-Commerce dataset, from raw CSVs to a queryable Data Warehouse in PostgreSQL.

## What this does

~100K orders spread across 9 raw CSV files (customers, products, sellers, orders, payments, reviews). The pipeline cleans them with Python and Pandas, loads them into PostgreSQL as a Data Warehouse, and validates everything with SQL. There's also a Streamlit dashboard on top for a quick visual read of the data.

## Stack

Python, Pandas, PostgreSQL, SQLAlchemy, SQL, Streamlit, Plotly.

## Schema design

I went with a Fact Constellation Schema (also called a Galaxy Schema): 3 Fact Tables sharing the same 4 Dimension Tables, instead of one big Fact Table.

The reason: merging orders, order_items, and payments into a single Fact Table causes a fan-out problem, where a payment amount ends up duplicated across every item in the same order, which quietly breaks any SUM() you run later. Splitting orders/items, reviews, and payments into their own Fact Tables, each at its own grain, avoids that.

![ERD - Galaxy Schema](ERD.png)

**Fact Tables**
| Table | Grain |
|---|---|
| `fact_order_items` | one item within an order |
| `fact_reviews` | one review per order (composite key: review_id + order_id, see below) |
| `fact_payments` | one payment at the order level |

**Dimension Tables**: `dim_customer`, `dim_product`, `dim_seller`, `dim_date`

## Things I found while checking the data

None of this was clean by default. These came up while running the actual Data Quality Checks after loading into Postgres:

- **`review_id` isn't actually unique.** Found 814 cases where the same review_id shows up under completely different order_ids. Ended up using `review_id + order_id` together as the real key.
- **`dim_date` was missing dates at first.** It was originally built from purchase dates only, which left 309 reviews pointing to dates that didn't exist in the table, since review dates aren't the same as purchase dates. Fixed by building dim_date from both orders and reviews combined.
- **759 reviews and 830 payments reference orders that never had any items.** Turned out 775 orders in the raw data got cancelled or marked unavailable before any items were recorded, but people still paid and/or left a review anyway. Left these as-is since they're real data, just documented them.
- **4 products had a weight of zero or less**, which isn't physically possible. Set those to NaN instead of pretending 0g is a real value.

## Structure

```
Data/raw/                  the 9 raw CSVs from Kaggle
src/
  build_dim_customer.py
  build_dim_product.py
  build_dim_seller.py
  build_dim_date.py
  build_fact_order_items.py
  build_fact_reviews.py
  build_fact_payments.py
  load_to_postgres.py      imports all of the above, loads them
  dashboard.py
  .streamlit/config.toml
sql/
  data_quality_checks.sql
ERD.png
README.md
```

Each `build_*.py` file is just one function you can import, and can also be run on its own for quick testing (`python build_dim_date.py`).

## Running it

```bash
pip install pandas sqlalchemy psycopg2-binary streamlit plotly
```

Set your own PostgreSQL password in `load_to_postgres.py` and `dashboard.py` (both have a `DB_URL` line near the top, currently set to `YOUR_PASSWORD` as a placeholder), then from inside `src`:

```bash
python load_to_postgres.py
streamlit run dashboard.py
```

## Data Quality Checks

SQL queries validating the Foreign Key integrity between every Fact and Dimension table are in `sql/data_quality_checks.sql`, including orphan-row checks using `LEFT JOIN ... WHERE ... IS NULL`.

## Data source

Brazilian E-Commerce Public Dataset by Olist, on Kaggle: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
