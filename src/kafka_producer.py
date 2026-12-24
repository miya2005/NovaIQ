import json
import os
import time

import psycopg2
from kafka import KafkaProducer
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

password = os.getenv("NOVAIQ_DB_PASSWORD")

if not password:
    raise ValueError(
        "NOVAIQ_DB_PASSWORD environment variable is not set."
    )

conn = None
cursor = None
producer = None

try:
    # PostgreSQL connection
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        database=os.getenv("DB_NAME", "novaiq"),
        user=os.getenv("DB_USER", "postgres"),
        password=password
    )

    cursor = conn.cursor()

    # Kafka producer connection
    producer = KafkaProducer(
        bootstrap_servers="localhost:9092",
        value_serializer=lambda value: json.dumps(value).encode("utf-8")
    )

    query = """
    SELECT
        order_id,
        customer_id,
        product_id,
        quantity,
        unit_price,
        total_amount,
        order_date
    FROM public.orders
    ORDER BY order_id;
    """

    cursor.execute(query)
    orders = cursor.fetchall()

    print("\n========================================")
    print("       NOVAIQ KAFKA PRODUCER")
    print("========================================")

    sent_count = 0

    for order in orders:
        event = {
            "order_id": order[0],
            "customer_id": order[1],
            "product_id": order[2],
            "quantity": order[3],
            "unit_price": float(order[4]),
            "total_amount": float(order[5]),
            "order_date": str(order[6])
        }

        future = producer.send("novaiq-orders", value=event)
        future.get(timeout=30)

        sent_count += 1

        print(f"Sent Order {order[0]} to Kafka")

        time.sleep(0.5)

    producer.flush()

    print("\n========================================")
    print("KAFKA PRODUCER COMPLETED")
    print(f"TOTAL ORDERS SENT: {sent_count}")
    print("========================================")

except Exception as error:
    print("\nKAFKA PRODUCER FAILED")
    print(f"Error: {error}")
    raise

finally:
    if producer is not None:
        producer.close()

    if cursor is not None:
        cursor.close()

    if conn is not None:
        conn.close()