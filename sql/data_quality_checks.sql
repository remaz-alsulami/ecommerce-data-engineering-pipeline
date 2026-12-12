-- ============================================================
-- Data Quality Checks
-- Verifies Foreign Key integrity across all Fact and Dimension
-- tables after loading into PostgreSQL.
-- ============================================================


-- ------------------------------------------------------------
-- fact_order_items: check every FK against its dimension
-- Expected result: 0 for all four
-- ------------------------------------------------------------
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


-- ------------------------------------------------------------
-- fact_reviews: date_id against dim_date
-- This one failed at first (309 orphans) because dim_date was
-- built from purchase dates only. Fixed by rebuilding dim_date
-- from orders + reviews combined. Expected result now: 0
-- ------------------------------------------------------------
SELECT 'orphan_review_dates' AS check_name, COUNT(*) AS result
FROM fact_reviews f
LEFT JOIN dim_date d ON f.date_id = d.date_id
WHERE d.date_id IS NULL;


-- ------------------------------------------------------------
-- fact_reviews and fact_payments: check their own FKs
-- Both link straight to the dimensions, not to fact_order_items.
-- Expected result: 0 for all four
-- ------------------------------------------------------------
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


-- ------------------------------------------------------------
-- fact_reviews / fact_payments: order_id against fact_order_items
-- These are NOT expected to be 0. 775 orders in the raw data
-- never received actual items (mostly cancelled or unavailable),
-- but some of those orders still have a payment and/or a review.
-- Expected: 759 for reviews, 830 for payments (documented, not a bug).
-- This is why the facts cannot be joined to each other on order_id:
-- they are separate facts that only meet through the dimensions.
-- ------------------------------------------------------------
SELECT 'reviews_orphan_orders' AS check_name, COUNT(*) AS result
FROM fact_reviews f
WHERE f.order_id NOT IN (SELECT DISTINCT order_id FROM fact_order_items)

UNION ALL

SELECT 'payments_orphan_orders', COUNT(*)
FROM fact_payments f
WHERE f.order_id NOT IN (SELECT DISTINCT order_id FROM fact_order_items);


-- ------------------------------------------------------------
-- fact_reviews: confirm the composite key
-- review_id alone is not unique (814 duplicates), but
-- (review_id + order_id) together is. Expected: 0
-- ------------------------------------------------------------
SELECT COUNT(*) AS duplicate_composite_key
FROM (
    SELECT review_id, order_id
    FROM fact_reviews
    GROUP BY review_id, order_id
    HAVING COUNT(*) > 1
) t;


-- ============================================================
-- Basic analytical queries (sanity checks that the warehouse
-- is actually usable, not just structurally correct)
-- ============================================================

-- Overall totals (all order statuses, amounts in R$)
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
