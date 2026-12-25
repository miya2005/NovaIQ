from pyspark.sql import SparkSession
from pyspark.sql.functions import col, round

spark = (
    SparkSession.builder
    .appName("NovaIQ PySpark Processing")
    .master("local[*]")
    .getOrCreate()
)

print("\n========================================")
print("       NOVAIQ PYSPARK PROCESSING")
print("========================================")

orders = spark.read.csv(
    "novaiq_anomaly_results.csv",
    header=True,
    inferSchema=True
)

print("\n--- Source Data ---")
orders.show()

processed = (
    orders
    .withColumn(
        "revenue_per_unit",
        round(col("total_amount") / col("quantity"), 2)
    )
    .select(
        "order_id",
        "customer_id",
        "product_id",
        "quantity",
        "unit_price",
        "total_amount",
        "revenue_per_unit",
        "order_date",
        "anomaly_label"
    )
)

print("\n--- Processed Data ---")
processed.show()

output_path = "data/pyspark_processed"

processed.write.mode("overwrite").parquet(output_path)

print(f"\nProcessed data saved to: {output_path}")

print("\n========================================")
print("PYSPARK PROCESSING COMPLETED")
print("========================================")

spark.stop()