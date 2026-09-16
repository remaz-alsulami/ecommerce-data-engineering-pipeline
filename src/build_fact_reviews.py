import pandas as pd


def build_fact_reviews(path):
    reviews = pd.read_csv(path + 'olist_order_reviews_dataset.csv')
    reviews['review_creation_date'] = pd.to_datetime(reviews['review_creation_date'])
    reviews['date_id'] = reviews['review_creation_date'].dt.strftime('%Y%m%d').astype(int)

    fact_reviews = reviews[[
        'review_id',
        'order_id',
        'review_score',
        'review_comment_message',
        'date_id'
    ]].copy()

    return fact_reviews


if __name__ == '__main__':
    df = build_fact_reviews('../Data/raw/')

    print("Duplicate review_id alone (expected > 0, not the real key):",
          df['review_id'].duplicated().sum())
    print("Duplicate (review_id + order_id) — the real composite key:",
          df.duplicated(subset=['review_id', 'order_id']).sum())
    print("\nShape:", df.shape)
    print("\nMissing values:\n", df.isnull().sum())
