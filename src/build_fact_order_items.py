import pandas as pd


def build_fact_order_items(path):
    orders = pd.read_csv(path + 'olist_orders_dataset.csv')
    orders['order_purchase_timestamp'] = pd.to_datetime(orders['order_purchase_timestamp'])

    order_items = pd.read_csv(path + 'olist_order_items_dataset.csv')

    fact_order_items = order_items.merge(
        orders[['order_id', 'customer_id', 'order_status', 'order_purchase_timestamp']],
        on='order_id',
        how='left'
    )

    fact_order_items['date_id'] = fact_order_items['order_purchase_timestamp'].dt.strftime('%Y%m%d').astype(int)

    fact_order_items = fact_order_items[[
        'order_item_id',
        'order_id',
        'product_id',
        'seller_id',
        'customer_id',
        'date_id',
        'price',
        'freight_value',
        'order_status'
    ]].copy()

    return fact_order_items


if __name__ == '__main__':
    df = build_fact_order_items('../Data/raw/')
    order_items_raw = pd.read_csv('../Data/raw/olist_order_items_dataset.csv')
    print("fact_order_items shape:", df.shape)
    print("original order_items shape:", order_items_raw.shape)
    print("Match:", df.shape[0] == order_items_raw.shape[0])
    print("\nMissing values after merge:\n", df.isnull().sum())
