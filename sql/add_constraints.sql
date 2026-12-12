-- Run after load_to_postgres.py.
-- pandas to_sql creates plain tables with no keys, so the primary keys
-- and foreign keys are added here.

-- Primary keys: dimensions
ALTER TABLE dim_date     ADD PRIMARY KEY (date_id);
ALTER TABLE dim_customer ADD PRIMARY KEY (customer_id);
ALTER TABLE dim_product  ADD PRIMARY KEY (product_id);
ALTER TABLE dim_seller   ADD PRIMARY KEY (seller_id);

-- Primary keys: facts (the grain of each table)
ALTER TABLE fact_order_items ADD PRIMARY KEY (order_id, order_item_id);
ALTER TABLE fact_reviews     ADD PRIMARY KEY (review_id, order_id);
ALTER TABLE fact_payments    ADD PRIMARY KEY (order_id, payment_sequential);

-- Foreign keys: every fact points only to dimensions, never to another fact
ALTER TABLE fact_order_items
    ADD FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id),
    ADD FOREIGN KEY (product_id)  REFERENCES dim_product (product_id),
    ADD FOREIGN KEY (seller_id)   REFERENCES dim_seller (seller_id),
    ADD FOREIGN KEY (date_id)     REFERENCES dim_date (date_id);

ALTER TABLE fact_reviews
    ADD FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id),
    ADD FOREIGN KEY (date_id)     REFERENCES dim_date (date_id);

ALTER TABLE fact_payments
    ADD FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id),
    ADD FOREIGN KEY (date_id)     REFERENCES dim_date (date_id);
