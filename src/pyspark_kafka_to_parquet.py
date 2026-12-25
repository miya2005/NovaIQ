from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, round
from pyspark.sql.types import (
    StructType,
    StructField,
    IntegerType,
    DoubleType,
    StringType
)

spark = (
    SparkSession.builder
    .appName("NovaIQ Kafka To Parquet")
    .master("local[*]")
    .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.13:4.2.0")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

schema = StructType([
    StructField("order_id", IntegerType(), True),
    StructField("customer_id", IntegerType(), True),
    StructField("product_id", IntegerType(), True),
    StructField("quantity", IntegerType(), True),
    StructField("unit_price", DoubleType(), True),
    StructField("total_amount", DoubleType(), True),
    StructField("order_date", StringType(), True)
])

print("\n========================================")
print("       NOVAIQ KAFKA TO PARQUET")
print("========================================")

raw_stream = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "novaiq-orders")
    .option("startingOffsets", "earliest")
    .load()
)

orders = (
    raw_stream
    .selectExpr("CAST(value AS STRING) AS json_value")
    .select(from_json(col("json_value"), schema).alias("order"))
    .select("order.*")
    .withColumn(
        "revenue_per_unit",
        round(col("total_amount") / col("quantity"), 2)
    )
)

query = (
    orders.writeStream
    .format("parquet")
    .outputMode("append")
    .option("path", "data/kafka_pyspark_processed_recovery")
    .option(
        "checkpointLocation",
        "data/checkpoints/kafka_pyspark_recovery"
    )
    .trigger(availableNow=True)
    .start()
)

query.awaitTermination()
print('KAFKA TO PARQUET: COMPLETED')
spark.stop()



