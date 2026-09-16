import pandas as pd


def build_dim_seller(path):
    sellers = pd.read_csv(path + 'olist_sellers_dataset.csv')

    dim_seller = sellers[[
        'seller_id',
        'seller_zip_code_prefix',
        'seller_city',
        'seller_state'
    ]].copy()

    return dim_seller


if __name__ == '__main__':
    df = build_dim_seller('../Data/raw/')
    print("Duplicate seller_id:", df['seller_id'].duplicated().sum())
    print("\nMissing values:\n", df.isnull().sum())
    print("\nShape:", df.shape)
