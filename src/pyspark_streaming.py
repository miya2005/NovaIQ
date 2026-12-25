from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json
from pyspark.sql.types import StructType, StructField, IntegerType, DoubleType, StringType

PROJECT = "/mnt/c/NovaIQ/NovaIQ_Project"

spark = (
    SparkSession.builder
    .appName("NovaIQ-Kafka-Streaming")
    .config(
        "spark.jars.packages",
        "org.apache.spark:spark-sql-kafka-0-10_2.13:4.1.0"
    )
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

schema = StructType([
    StructField("order_id", IntegerType()),
    StructField("customer_id", IntegerType()),
    StructField("product_id", IntegerType()),
    StructField("quantity", IntegerType()),
    StructField("unit_price", DoubleType()),
    StructField("total_amount", DoubleType()),
    StructField("order_date", StringType())
])

print("NOVAIQ PYSPARK STREAMING STARTED")

kafka_df = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "novaiq-orders")
    .option("startingOffsets", "earliest")
    .load()
)

orders = (
    kafka_df
    .selectExpr("CAST(value AS STRING) AS json_data")
    .select(from_json(col("json_data"), schema).alias("data"))
    .select("data.*")
)

query = (
    orders.writeStream
    .format("parquet")
    .option("path", PROJECT + "/data/kafka_parquet")
    .option("checkpointLocation", PROJECT + "/data/kafka_checkpoint")
    .trigger(availableNow=True)
    .start()
)

query.awaitTermination()

print("PYSPARK STREAMING COMPLETED")
print("OUTPUT: data/kafka_parquet")

spark.stop()
