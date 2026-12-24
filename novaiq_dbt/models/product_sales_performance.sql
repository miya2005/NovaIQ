with orders as (

    select
        order_id,
        product_id,
        quantity,
        unit_price,
        total_amount,
        order_date
    from {{ source('public', 'orders') }}

),

products as (

    select
        product_id,
        product_name
    from {{ source('public', 'products') }}

),

product_sales as (

    select
        product_id,
        count(distinct order_id) as total_orders,
        sum(quantity) as total_quantity,
        sum(total_amount) as total_revenue,
        avg(unit_price) as average_unit_price,
        min(order_date) as first_order_date,
        max(order_date) as last_order_date
    from orders
    group by product_id

)

select
    p.product_id,
    p.product_name,
    coalesce(ps.total_orders, 0) as total_orders,
    coalesce(ps.total_quantity, 0) as total_quantity,
    coalesce(ps.total_revenue, 0) as total_revenue,
    coalesce(ps.average_unit_price, 0) as average_unit_price,
    ps.first_order_date,
    ps.last_order_date

from products p
left join product_sales ps
    on p.product_id = ps.product_id
