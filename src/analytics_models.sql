-- ============================================================
-- NovaIQ ANALYTICS MODELS
-- ============================================================

CREATE SCHEMA IF NOT EXISTS analytics;


-- ============================================================
-- 1. ORDER PERFORMANCE
-- ============================================================

CREATE OR REPLACE VIEW analytics.order_performance AS
SELECT
    fo.order_id,
    fo.order_date,
    fo.quantity,
    fo.order_status,
    fo.revenue,
    fo.cost,
    fo.profit,
    dc.customer_id,
    dc.customer_name,
    dc.city AS customer_city,
    dc.state AS customer_state,
    dp.product_id,
    dp.product_name,
    dp.category,
    dp.unit_price,
    dp.cost_price
FROM warehouse.fact_orders fo
LEFT JOIN warehouse.dim_customers dc
    ON fo.customer_key = dc.customer_key
LEFT JOIN warehouse.dim_products dp
    ON fo.product_key = dp.product_key;


-- ============================================================
-- 2. PRODUCT PERFORMANCE
-- ============================================================

CREATE OR REPLACE VIEW analytics.product_performance AS
SELECT
    dp.product_id,
    dp.product_name,
    dp.category,
    dp.unit_price,
    dp.cost_price,
    COALESCE(SUM(fo.quantity), 0) AS units_sold,
    COALESCE(SUM(fo.revenue), 0) AS revenue,
    COALESCE(SUM(fo.cost), 0) AS cost,
    COALESCE(SUM(fo.profit), 0) AS profit
FROM warehouse.dim_products dp
LEFT JOIN warehouse.fact_orders fo
    ON dp.product_key = fo.product_key
GROUP BY
    dp.product_id,
    dp.product_name,
    dp.category,
    dp.unit_price,
    dp.cost_price;


-- ============================================================
-- 3. INVENTORY RISK
-- ============================================================

CREATE OR REPLACE VIEW analytics.inventory_risk AS
SELECT
    fi.inventory_key,
    dp.product_id,
    dp.product_name,
    dp.category,
    ds.supplier_id,
    ds.supplier_name,
    fi.stock_quantity,
    fi.reorder_level,
    fi.inventory_date,
    CASE
        WHEN fi.stock_quantity <= fi.reorder_level
            THEN 'REORDER'
        WHEN fi.stock_quantity <= fi.reorder_level * 1.5
            THEN 'WATCH'
        ELSE 'HEALTHY'
    END AS inventory_status
FROM warehouse.fact_inventory fi
LEFT JOIN warehouse.dim_products dp
    ON fi.product_key = dp.product_key
LEFT JOIN warehouse.dim_suppliers ds
    ON fi.supplier_key = ds.supplier_key;


-- ============================================================
-- 4. DELIVERY PERFORMANCE
-- ============================================================

CREATE OR REPLACE VIEW analytics.delivery_performance AS
SELECT
    fd.delivery_id,
    fd.order_id,
    fd.warehouse_name,
    fd.courier_partner,
    fd.dispatch_date,
    fd.expected_delivery_date,
    fd.actual_delivery_date,
    fd.delivery_status,
    fd.delay_days,
    fd.delivery_city,
    CASE
        WHEN fd.delay_days > 0 THEN 'DELAYED'
        ELSE 'ON_TIME'
    END AS delivery_performance
FROM warehouse.fact_deliveries fd;


-- ============================================================
-- 5. CUSTOMER PERFORMANCE
-- ============================================================

CREATE OR REPLACE VIEW analytics.customer_performance AS
SELECT
    dc.customer_id,
    dc.customer_name,
    dc.city,
    dc.state,
    dc.country,
    COUNT(fo.order_id) AS total_orders,
    COALESCE(SUM(fo.quantity), 0) AS units_purchased,
    COALESCE(SUM(fo.revenue), 0) AS total_revenue,
    COALESCE(SUM(fo.profit), 0) AS total_profit
FROM warehouse.dim_customers dc
LEFT JOIN warehouse.fact_orders fo
    ON dc.customer_key = fo.customer_key
GROUP BY
    dc.customer_id,
    dc.customer_name,
    dc.city,
    dc.state,
    dc.country;


-- ============================================================
-- 6. DAILY SALES
-- ============================================================

CREATE OR REPLACE VIEW analytics.daily_sales AS
SELECT
    fo.order_date,
    COUNT(DISTINCT fo.order_id) AS orders,
    SUM(fo.quantity) AS units_sold,
    SUM(fo.revenue) AS revenue,
    SUM(fo.cost) AS cost,
    SUM(fo.profit) AS profit
FROM warehouse.fact_orders fo
GROUP BY fo.order_date
ORDER BY fo.order_date;