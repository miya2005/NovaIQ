{% macro show_customer_columns() %}
    {% set results = run_query("select string_agg(column_name, ' | ' order by ordinal_position) from information_schema.columns where table_schema = 'public' and table_name = 'customers'") %}
    {% if execute %}
        {{ log(results.rows[0][0], info=True) }}
    {% endif %}
{% endmacro %}
