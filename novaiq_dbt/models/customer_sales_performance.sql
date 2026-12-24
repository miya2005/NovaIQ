with orders as (

    select
        order_id,
        customer_id,
        order_date,
        quantity,
        total_amount
    from {{ source('public', 'orders') }}

),

customers as (

    select
        customer_id,
        customer_name,
        email,
        city,
        state,
        country,
        customer_segment
    from {{ source('public', 'customers') }}

),

customer_sales as (

    select
        customer_id,
        count(distinct order_id) as total_orders,
        sum(quantity) as total_quantity,
        sum(total_amount) as total_revenue,
        avg(total_amount) as average_order_value,
        min(order_date) as first_order_date,
        max(order_date) as last_order_date
    from orders
    group by customer_id

)

select
    c.customer_id,
    c.customer_name,
    c.email,
    c.city,
    c.state,
    c.country,
    c.customer_segment,
    coalesce(cs.total_orders, 0) as total_orders,
    coalesce(cs.total_quantity, 0) as total_quantity,
    coalesce(cs.total_revenue, 0) as total_revenue,
    coalesce(cs.average_order_value, 0) as average_order_value,
    cs.first_order_date,
    cs.last_order_date

from customers c
left join customer_sales cs
    on c.customer_id = cs.customer_id
