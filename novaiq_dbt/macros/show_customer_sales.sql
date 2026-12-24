{% macro show_customer_sales() %}
    {% set relation = ref('customer_sales_performance') %}

    {% set sql %}
        select
            customer_id,
            customer_name,
            customer_segment,
            total_orders,
            total_quantity,
            total_revenue,
            average_order_value,
            first_order_date,
            last_order_date
        from {{ relation }}
        order by total_revenue desc
        limit 10
    {% endset %}

    {% set results = run_query(sql) %}

    {% if execute %}
        {% for row in results.rows %}
            {{ log(row, info=True) }}
        {% endfor %}
    {% endif %}
{% endmacro %}
