-- Data quality checks, run after loading

-- Row counts: compare with the row counts of the raw CSV files (dim_date has no raw equivalent)
SELECT 'dim_date' AS table_name, COUNT(*) AS row_count FROM dim_date
UNION ALL SELECT 'dim_customer', COUNT(*) FROM dim_customer
UNION ALL SELECT 'dim_product', COUNT(*) FROM dim_product
UNION ALL SELECT 'dim_seller', COUNT(*) FROM dim_seller
UNION ALL SELECT 'fact_order_items', COUNT(*) FROM fact_order_items
UNION ALL SELECT 'fact_reviews', COUNT(*) FROM fact_reviews
UNION ALL SELECT 'fact_payments', COUNT(*) FROM fact_payments;

-- fact_order_items: every FK should match a dimension row (expect 0)
SELECT 'orphan_customers' AS check_name, COUNT(*) AS result
FROM fact_order_items f
LEFT JOIN dim_customer d ON f.customer_id = d.customer_id
WHERE d.customer_id IS NULL

UNION ALL

SELECT 'orphan_products', COUNT(*)
FROM fact_order_items f
LEFT JOIN dim_product d ON f.product_id = d.product_id
WHERE d.product_id IS NULL

UNION ALL

SELECT 'orphan_sellers', COUNT(*)
FROM fact_order_items f
LEFT JOIN dim_seller d ON f.seller_id = d.seller_id
WHERE d.seller_id IS NULL

UNION ALL

SELECT 'orphan_dates', COUNT(*)
FROM fact_order_items f
LEFT JOIN dim_date d ON f.date_id = d.date_id
WHERE d.date_id IS NULL;

-- fact_reviews: review dates must exist in dim_date (expect 0)
SELECT 'orphan_review_dates' AS check_name, COUNT(*) AS result
FROM fact_reviews f
LEFT JOIN dim_date d ON f.date_id = d.date_id
WHERE d.date_id IS NULL;

-- fact_reviews and fact_payments: FKs to dim_customer and dim_date (expect 0)
SELECT 'reviews_orphan_customers' AS check_name, COUNT(*) AS result
FROM fact_reviews f
LEFT JOIN dim_customer d ON f.customer_id = d.customer_id
WHERE d.customer_id IS NULL

UNION ALL

SELECT 'payments_orphan_customers', COUNT(*)
FROM fact_payments f
LEFT JOIN dim_customer d ON f.customer_id = d.customer_id
WHERE d.customer_id IS NULL

UNION ALL

SELECT 'payments_orphan_dates', COUNT(*)
FROM fact_payments f
LEFT JOIN dim_date d ON f.date_id = d.date_id
WHERE d.date_id IS NULL

UNION ALL

SELECT 'payments_null_customer_or_date', COUNT(*)
FROM fact_payments
WHERE customer_id IS NULL OR date_id IS NULL;

-- Reviews and payments whose order has no items.
-- Expected 759 and 830: those orders were cancelled or unavailable
SELECT 'reviews_orphan_orders' AS check_name, COUNT(*) AS result
FROM fact_reviews f
WHERE f.order_id NOT IN (SELECT DISTINCT order_id FROM fact_order_items)

UNION ALL

SELECT 'payments_orphan_orders', COUNT(*)
FROM fact_payments f
WHERE f.order_id NOT IN (SELECT DISTINCT order_id FROM fact_order_items);

-- fact_reviews: (review_id, order_id) must be unique (expect 0)
SELECT COUNT(*) AS duplicate_composite_key
FROM (
    SELECT review_id, order_id
    FROM fact_reviews
    GROUP BY review_id, order_id
    HAVING COUNT(*) > 1
) t;

-- Sanity checks that the warehouse is usable

-- Totals (all statuses, amounts in R$)
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(*) AS total_items,
    ROUND(SUM(price)::numeric, 2) AS total_revenue,
    ROUND(SUM(freight_value)::numeric, 2) AS total_freight
FROM fact_order_items;

-- Top 5 categories by revenue
SELECT
    p.product_category_name_english,
    COUNT(*) AS items_sold,
    ROUND(SUM(f.price)::numeric, 2) AS revenue
FROM fact_order_items f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.product_category_name_english
ORDER BY revenue DESC
LIMIT 5;

-- Monthly revenue trend
SELECT
    d.year,
    d.month_name,
    ROUND(SUM(f.price)::numeric, 2) AS monthly_revenue
FROM fact_order_items f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;
