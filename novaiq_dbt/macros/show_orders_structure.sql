{% macro show_orders_structure() %}
    {% set results = run_query("select column_name, data_type from information_schema.columns where table_schema = 'public' and table_name = 'orders' order by ordinal_position") %}
    {% if execute %}
        {% for row in results.rows %}
            {{ log(row, info=True) }}
        {% endfor %}
    {% endif %}
{% endmacro %}
