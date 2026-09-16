-- Check if every customer/product/seller/date in fact_order_items actually exists
-- Should be 0 for all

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



-- Check if every date in fact_reviews exists in dim_date
-- Should be 0

SELECT 'orphan_review_dates' AS check_name, COUNT(*) AS result
FROM fact_reviews f
LEFT JOIN dim_date d ON f.date_id = d.date_id
WHERE d.date_id IS NULL;



-- Orders with a review or payment but no items (cancelled/unavailable orders)
-- Not expected to be 0 — this is normal here

SELECT 'reviews_orphan_orders' AS check_name, COUNT(*) AS result
FROM fact_reviews f
WHERE f.order_id NOT IN (SELECT DISTINCT order_id FROM fact_order_items)

UNION ALL

SELECT 'payments_orphan_orders', COUNT(*)
FROM fact_payments f
WHERE f.order_id NOT IN (SELECT DISTINCT order_id FROM fact_order_items);




-- Check that review_id + order_id together are unique
-- Should be 0
SELECT COUNT(*) AS duplicate_composite_key
FROM (
    SELECT review_id, order_id
    FROM fact_reviews
    GROUP BY review_id, order_id
    HAVING COUNT(*) > 1
) t;




-- Basic analytical queries 

-- Total orders, items, revenue, and freight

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
