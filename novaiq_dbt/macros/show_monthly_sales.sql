{% macro show_monthly_sales() %}

    {% set relation = ref('monthly_sales_performance') %}

    {% set sql %}
        select
            sales_month,
            total_orders,
            total_customers,
            total_products,
            total_quantity,
            total_revenue,
            average_order_value
        from {{ relation }}
        order by sales_month
    {% endset %}

    {% set results = run_query(sql) %}

    {% if execute %}
        {% for row in results.rows %}
            {{ log(row, info=True) }}
        {% endfor %}
    {% endif %}

{% endmacro %}
