-- NovaIQ Sales Analytics
-- Product-wise sales performance

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.unit_price,
    p.cost_price,
    SUM(o.quantity) AS units_sold,
    SUM(o.quantity * p.unit_price) AS total_revenue,
    SUM(o.quantity * (p.unit_price - p.cost_price)) AS total_profit
FROM public.orders o
JOIN public.products p
    ON o.product_id = p.product_id
GROUP BY
    p.product_id,
    p.product_name,
    p.category,
    p.unit_price,
    p.cost_price
ORDER BY
    total_revenue DESC;