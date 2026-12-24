{% macro show_product_sales() %}

    {% set relation = ref('product_sales_performance') %}

    {% set sql %}
        select
            product_id,
            product_name,
            total_orders,
            total_quantity,
            total_revenue,
            average_unit_price,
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
