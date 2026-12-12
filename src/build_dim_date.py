import pandas as pd


def build_dim_date(path):
    # dim_date is built from every date used by any fact table
    # (orders + reviews), not just purchase dates. The data quality checks
    # found 309 orphan date_ids in fact_reviews when only purchase dates
    # were used, because review dates differ from purchase dates.

    orders = pd.read_csv(path + 'olist_orders_dataset.csv')
    orders['order_purchase_timestamp'] = pd.to_datetime(orders['order_purchase_timestamp'])

    reviews = pd.read_csv(path + 'olist_order_reviews_dataset.csv')
    reviews['review_creation_date'] = pd.to_datetime(reviews['review_creation_date'])

    all_dates = pd.concat([
        orders['order_purchase_timestamp'].dt.date,
        reviews['review_creation_date'].dt.date
    ])
    unique_dates = pd.to_datetime(all_dates.unique())

    dim_date = pd.DataFrame({'full_date': unique_dates})
    dim_date['date_id'] = dim_date['full_date'].dt.strftime('%Y%m%d').astype(int)
    dim_date['day'] = dim_date['full_date'].dt.day
    dim_date['month'] = dim_date['full_date'].dt.month
    dim_date['year'] = dim_date['full_date'].dt.year
    dim_date['day_name'] = dim_date['full_date'].dt.day_name()
    dim_date['month_name'] = dim_date['full_date'].dt.month_name()

    dim_date = dim_date[['date_id', 'full_date', 'day', 'month', 'year', 'day_name', 'month_name']]
    dim_date = dim_date.sort_values('date_id').reset_index(drop=True)

    return dim_date


# This block only runs when the file is executed directly (quick test).
# It does not run when the function is imported, e.g. by load_to_postgres.py
if __name__ == '__main__':
    df = build_dim_date('../Data/raw/')
    print("Shape:", df.shape)
    print("\nFirst 5 rows:\n", df.head())
    print("\nLast 5 rows:\n", df.tail())
