with orders as (

    select
        order_id,
        customer_id,
        product_id,
        order_date,
        quantity,
        total_amount
    from {{ source('public', 'orders') }}

)

select
    count(distinct order_id) as total_orders,
    count(distinct customer_id) as total_customers,
    count(distinct product_id) as total_products,
    sum(quantity) as total_quantity,
    sum(total_amount) as total_revenue,
    avg(total_amount) as average_order_value,
    min(order_date) as first_order_date,
    max(order_date) as last_order_date

from orders
