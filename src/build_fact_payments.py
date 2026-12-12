import pandas as pd


def build_fact_payments(path):
    payments = pd.read_csv(path + 'olist_order_payments_dataset.csv')

    orders = pd.read_csv(path + 'olist_orders_dataset.csv')
    orders['order_purchase_timestamp'] = pd.to_datetime(orders['order_purchase_timestamp'])
    orders['date_id'] = orders['order_purchase_timestamp'].dt.strftime('%Y%m%d').astype(int)

    # customer_id and date_id come from the order each payment belongs to
    fact_payments = payments.merge(
        orders[['order_id', 'customer_id', 'date_id']],
        on='order_id',
        how='left',
        validate='many_to_one'
    )

    fact_payments = fact_payments[[
        'order_id',
        'payment_sequential',
        'customer_id',
        'date_id',
        'payment_type',
        'payment_installments',
        'payment_value'
    ]].copy()

    return fact_payments


if __name__ == '__main__':
    df = build_fact_payments('../Data/raw/')
    print("Duplicate (order_id + payment_sequential):",
          df.duplicated(subset=['order_id', 'payment_sequential']).sum())
    print("\nShape:", df.shape)
    print("\nMissing values:\n", df.isnull().sum())
    print("\npayment_value <= 0:", (df['payment_value'] <= 0).sum())
