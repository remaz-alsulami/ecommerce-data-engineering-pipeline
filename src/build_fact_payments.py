import pandas as pd


def build_fact_payments(path):
    payments = pd.read_csv(path + 'olist_order_payments_dataset.csv')

    fact_payments = payments[[
        'order_id',
        'payment_sequential',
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
