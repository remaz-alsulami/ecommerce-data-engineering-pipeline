import pandas as pd


def build_fact_reviews(path):
    reviews = pd.read_csv(path + 'olist_order_reviews_dataset.csv')
    reviews['review_creation_date'] = pd.to_datetime(reviews['review_creation_date'])
    reviews['date_id'] = reviews['review_creation_date'].dt.strftime('%Y%m%d').astype(int)

    orders = pd.read_csv(path + 'olist_orders_dataset.csv')

    # customer_id comes from the order the review belongs to, so the fact
    # links to dim_customer directly. date_id here is the review date.
    fact_reviews = reviews.merge(
        orders[['order_id', 'customer_id']],
        on='order_id',
        how='left',
        validate='many_to_one'
    )

    fact_reviews = fact_reviews[[
        'review_id',
        'order_id',
        'customer_id',
        'review_score',
        'review_comment_message',
        'date_id'
    ]].copy()

    return fact_reviews


if __name__ == '__main__':
    df = build_fact_reviews('../Data/raw/')
    # review_id alone is not unique. The real key is (review_id + order_id).
    print("Duplicate review_id alone (expected > 0, not the real key):",
          df['review_id'].duplicated().sum())
    print("Duplicate (review_id + order_id), the real composite key:",
          df.duplicated(subset=['review_id', 'order_id']).sum())
    print("\nShape:", df.shape)
    print("\nMissing values:\n", df.isnull().sum())
