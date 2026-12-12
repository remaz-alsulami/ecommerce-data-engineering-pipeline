import pandas as pd


def build_dim_product(path):
    products = pd.read_csv(path + 'olist_products_dataset.csv')
    category_translation = pd.read_csv(path + 'product_category_name_translation.csv')

    dim_product = products.merge(category_translation, on='product_category_name', how='left')

    dim_product = dim_product[[
        'product_id',
        'product_category_name',
        'product_category_name_english',
        'product_photos_qty',
        'product_weight_g',
        'product_length_cm',
        'product_height_cm',
        'product_width_cm'
    ]].copy()

    # Fill missing text values with 'Unknown'. This also covers categories that
    # exist in products but are missing from the translation file (e.g. pc_gamer).
    dim_product['product_category_name'] = dim_product['product_category_name'].fillna('Unknown')
    dim_product['product_category_name_english'] = dim_product['product_category_name_english'].fillna('Unknown')
    dim_product['product_photos_qty'] = dim_product['product_photos_qty'].fillna(0)

    # A weight of zero or less is not physically possible, so set it to NaN
    dim_product.loc[dim_product['product_weight_g'] <= 0, 'product_weight_g'] = pd.NA

    return dim_product


if __name__ == '__main__':
    df = build_dim_product('../Data/raw/')
    print("Duplicate product_id:", df['product_id'].duplicated().sum())
    print("\nMissing values:\n", df.isnull().sum())
    print("\nShape:", df.shape)
