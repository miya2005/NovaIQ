import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(__file__)
SQL_FILE = os.path.join(BASE_DIR, "analytics_models.sql")

with open(SQL_FILE, "r", encoding="utf-8") as file:
    sql = file.read()

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

try:
    cur = conn.cursor()
    cur.execute(sql)
    conn.commit()

    print("=" * 60)
    print("NovaIQ ANALYTICS MODELS")
    print("=" * 60)
    print("PASS  analytics.order_performance")
    print("PASS  analytics.product_performance")
    print("PASS  analytics.inventory_risk")
    print("PASS  analytics.delivery_performance")
    print("PASS  analytics.customer_performance")
    print("PASS  analytics.daily_sales")
    print("=" * 60)
    print("ANALYTICS MODELS CREATED SUCCESSFULLY")
    print("=" * 60)

    cur.close()

except Exception as error:
    conn.rollback()
    print("ANALYTICS MODEL CREATION FAILED")
    print(error)
    raise

finally:
    conn.close()