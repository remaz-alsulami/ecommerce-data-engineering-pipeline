# E-Commerce Data Engineering Pipeline

An end-to-end data pipeline built on the Olist Brazilian E-Commerce dataset, from raw CSVs to a queryable Data Warehouse in PostgreSQL.

## What this does

~100K orders spread across 9 raw CSV files (customers, products, sellers, orders, payments, reviews, and more). The pipeline uses 8 of them (the geolocation file is not used), cleans them with Python and Pandas, loads them into PostgreSQL as a Data Warehouse, and validates everything with SQL. There's also a Streamlit dashboard on top for a quick visual read of the data.

## Stack

Python, Pandas, PostgreSQL, SQLAlchemy, SQL, Streamlit, Plotly.

## Schema design

I went with a Fact Constellation Schema (also called a Galaxy Schema): 3 Fact Tables linked to 4 Dimension Tables, instead of one big Fact Table. Customer and date are shared by all three facts, product and seller only by the order items. Each Fact links only to Dimensions, never to another Fact.

The reason: merging orders, order_items, and payments into a single Fact Table causes a fan-out problem, where a payment amount ends up duplicated across every item in the same order, which quietly breaks any SUM() you run later. Splitting orders/items, reviews, and payments into their own Fact Tables, each at its own grain, avoids that.

![ERD - Galaxy Schema](ERD.png)

**Fact Tables**
| Table | Grain | Linked dimensions |
|---|---|---|
| `fact_order_items` | one item within an order | customer, product, seller, date |
| `fact_reviews` | one review per order (key: review_id + order_id, see below) | customer, date |
| `fact_payments` | one payment at the order level | customer, date |

**Dimension Tables**: `dim_customer`, `dim_product`, `dim_seller`, `dim_date`

`order_id` appears in all three facts, but it is not a foreign key between them. It is not unique in `fact_order_items` (one row per item), so the facts only meet through the dimensions they share (customer and date). The raw payments and reviews files have no customer or date, so those columns come from the orders table (a many-to-one merge that loses no rows).

**Keys.** pandas `to_sql` creates tables without any keys, so `sql/add_constraints.sql` adds the primary and foreign keys after loading. `load_to_postgres.py` runs it automatically.

## Things I found while checking the data

None of this was clean by default. These came up while running the actual Data Quality Checks after loading into Postgres:

- **`review_id` isn't actually unique.** 789 review_ids show up more than once (814 extra rows), each time under a different order_id. Ended up using `review_id + order_id` together as the real key.
- **`dim_date` was missing dates at first.** It was originally built from purchase dates only, which left 309 reviews pointing to 49 dates that didn't exist in the table, since review dates aren't the same as purchase dates. Fixed by building dim_date from both orders and reviews combined.
- **759 reviews and 830 payments reference orders that never had any items.** Turned out 775 orders in the raw data never got any items (603 unavailable, 164 canceled, a handful still in earlier stages), but some of them still have a payment or a review. Left these as-is since they're real data, just documented them. This is also why the facts can't be joined to each other on order_id.
- **Revenue depends on order status.** About 2.7% of item revenue comes from orders that were not delivered. The dashboard defaults to delivered orders only, with a sidebar filter to include other statuses. Amounts are in Brazilian reais (R$).
- **4 products had a weight of zero or less**, which isn't physically possible. Set those to NaN instead of pretending 0g is a real value.

## Structure

```
Data/raw/                  the raw CSVs (not in the repo, see Running it)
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
  add_constraints.sql      primary and foreign keys, run after loading
  data_quality_checks.sql
requirements.txt
ERD.png
README.md
```

Each `build_*.py` file is just one function you can import, and can also be run on its own for quick testing (`python build_dim_date.py`).

## Running it

The raw data is not in this repo. Download the 9 CSV files from the Kaggle link below and put them in `Data/raw/` at the project root.

```bash
pip install -r requirements.txt
```

Create a PostgreSQL database, then set your own PostgreSQL password in `load_to_postgres.py` and `dashboard.py` (both have a `DB_URL` line near the top, currently set to `YOUR_PASSWORD` as a placeholder), then run from inside `src`:

```bash
python load_to_postgres.py
streamlit run dashboard.py
```

## Data Quality Checks

SQL queries validating the Foreign Key integrity between every Fact and Dimension table are in `sql/data_quality_checks.sql`, including orphan-row checks using `LEFT JOIN ... WHERE ... IS NULL`. The database itself also enforces the keys now, so a bad load fails instead of passing silently.

## Data source

Brazilian E-Commerce Public Dataset by Olist, on Kaggle: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
