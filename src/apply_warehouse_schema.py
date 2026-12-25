import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

schema_file = os.path.join(
    os.path.dirname(__file__),
    "warehouse_schema.sql"
)

with open(schema_file, "r", encoding="utf-8") as file:
    sql = file.read()

connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cursor = connection.cursor()

try:
    cursor.execute(sql)
    connection.commit()

    print("=" * 60)
    print("NovaIQ WAREHOUSE SCHEMA")
    print("=" * 60)
    print("Warehouse schema created successfully.")
    print("Dimensions: dim_customers, dim_products, dim_suppliers")
    print("Facts: fact_orders, fact_inventory, fact_deliveries")
    print("=" * 60)

except Exception as error:
    connection.rollback()
    print("Warehouse schema creation FAILED:")
    print(error)
    raise

finally:
    cursor.close()
    connection.close()