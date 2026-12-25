from db_connection import get_connection
import pandas as pd
from sklearn.ensemble import IsolationForest

conn = get_connection()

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
ORDER BY order_date;
"""

df = pd.read_sql(query, conn)

conn.close()

df["order_date"] = pd.to_datetime(df["order_date"])

features = df[
    ["quantity", "unit_price", "total_amount"]
].copy()

model = IsolationForest(
    contamination=0.10,
    random_state=42
)

model.fit(features)

df["anomaly_score"] = model.decision_function(features)

df["anomaly"] = model.predict(features)

df["anomaly_label"] = df["anomaly"].map({
    1: "Normal",
    -1: "Anomaly"
})

print("\n=== NovaIQ Anomaly Detection ===")

print(
    df[
        [
            "order_id",
            "quantity",
            "unit_price",
            "total_amount",
            "anomaly_score",
            "anomaly_label"
        ]
    ].to_string(index=False)
)

print("\n=== Detected Anomalies ===")

print(
    df[df["anomaly_label"] == "Anomaly"][
        [
            "order_id",
            "quantity",
            "unit_price",
            "total_amount",
            "anomaly_score"
        ]
    ].to_string(index=False)
)

df.to_csv(
    "novaiq_anomaly_results.csv",
    index=False
)

print("\nSaved: novaiq_anomaly_results.csv")