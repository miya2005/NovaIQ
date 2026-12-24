import json
from kafka import KafkaConsumer

consumer = KafkaConsumer(
    "novaiq-orders",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="novaiq-consumer-group",
    value_deserializer=lambda value: json.loads(value.decode("utf-8"))
)

print("\n========================================")
print("       NOVAIQ KAFKA CONSUMER")
print("========================================")

count = 0

for message in consumer:
    order = message.value

    print(
        f"Received Order {order['order_id']} | "
        f"Customer: {order['customer_id']} | "
        f"Product: {order['product_id']} | "
        f"Amount: {order['total_amount']}"
    )

    count += 1

    if count >= 20:
        break

consumer.close()

print("\n========================================")
print(f"CONSUMED {count} ORDERS SUCCESSFULLY")
print("========================================")