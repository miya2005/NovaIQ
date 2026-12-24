{% macro show_tables() %}
    {% set results = run_query("select table_schema, table_name, table_type from information_schema.tables where table_schema = 'public' order by table_name") %}
    {% if execute %}
        {% for row in results.rows %}
            {{ log(row, info=True) }}
        {% endfor %}
    {% endif %}
{% endmacro %}
