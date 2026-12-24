{% macro show_sales_kpi() %}

    {% set relation = ref('sales_kpi') %}

    {% set sql %}
        select
            total_orders,
            total_customers,
            total_products,
            total_quantity,
            total_revenue,
            average_order_value,
            first_order_date,
            last_order_date
        from {{ relation }}
    {% endset %}

    {% set results = run_query(sql) %}

    {% if execute %}
        {% for row in results.rows %}
            {{ log(row, info=True) }}
        {% endfor %}
    {% endif %}

{% endmacro %}
