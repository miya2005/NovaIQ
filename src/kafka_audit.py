import json
import time
from collections import Counter
from kafka import KafkaConsumer

print("\n========== NOVAIQ KAFKA DATA AUDIT ==========")

consumer = KafkaConsumer(
    "novaiq-orders",
    bootstrap_servers="localhost:9092",
    group_id=f"novaiq-audit-{int(time.time())}",
    auto_offset_reset="earliest",
    enable_auto_commit=False,
    consumer_timeout_ms=10000,
    value_deserializer=lambda x: json.loads(x.decode("utf-8"))
)

orders = []
partition_counts = Counter()

for message in consumer:
    orders.append(message.value)
    partition_counts[message.partition] += 1

consumer.close()

ids = [int(order["order_id"]) for order in orders]
unique_ids = set(ids)
duplicates = {k: v for k, v in Counter(ids).items() if v > 1}
missing = sorted(set(range(1, 21)) - unique_ids)

print(f"\nTotal Messages       : {len(orders)}")
print(f"Unique Order IDs     : {len(unique_ids)}")
print(f"Duplicate Order IDs  : {duplicates}")
print(f"Missing Order IDs    : {missing}")
print("\nPartition Distribution:")
for partition, count in sorted(partition_counts.items()):
    print(f"Partition {partition}: {count} messages")

print("\n========== AUDIT COMPLETED ==========")
