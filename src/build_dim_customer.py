import pandas as pd


def build_dim_customer(path):
    customers = pd.read_csv(path + 'olist_customers_dataset.csv')

    dim_customer = customers[[
        'customer_id',
        'customer_unique_id',
        'customer_zip_code_prefix',
        'customer_city',
        'customer_state'
    ]].copy()

    return dim_customer


if __name__ == '__main__':
    df = build_dim_customer('../Data/raw/')
    print("Duplicate customer_id:", df['customer_id'].duplicated().sum())
    print("\nShape:", df.shape)
    print("\nFirst 5 rows:\n", df.head())
