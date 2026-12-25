from db_connection import get_connection
import pandas as pd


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
ORDER BY total_amount DESC;
"""

df = pd.read_sql(query, conn)
conn.close()

df["order_date"] = pd.to_datetime(df["order_date"])

total_revenue = df["total_amount"].sum()
total_orders = len(df)
average_order_value = df["total_amount"].mean()

highest_order = df.iloc[0]

highest_quantity_order = df.loc[
    df["quantity"].idxmax()
]

anomaly_file = "novaiq_anomaly_results.csv"

anomalies = pd.read_csv(anomaly_file)

anomalies = anomalies[
    anomalies["anomaly_label"] == "Anomaly"
]

print("\n========================================")
print("       NovaIQ AI BUSINESS INSIGHTS")
print("========================================")

print(f"\nTotal Revenue: INR {total_revenue:,.2f}")
print(f"Total Orders: {total_orders}")
print(f"Average Order Value: INR {average_order_value:,.2f}")

print("\n--- Key Business Insights ---")

print(
    f"\n1. Highest-value order: "
    f"Order {int(highest_order['order_id'])} "
    f"generated INR {highest_order['total_amount']:,.2f}."
)

print(
    f"\n2. Highest quantity order: "
    f"Order {int(highest_quantity_order['order_id'])} "
    f"contained {int(highest_quantity_order['quantity'])} units."
)

print(
    f"\n3. Anomaly detection identified "
    f"{len(anomalies)} unusual orders."
)

if len(anomalies) > 0:

    print("\n--- Detected Unusual Orders ---")

    for _, row in anomalies.iterrows():

        print(
            f"Order {int(row['order_id'])}: "
            f"INR {row['total_amount']:,.2f} "
            f"(Anomaly Score: {row['anomaly_score']:.4f})"
        )

print("\n--- AI-Style Business Summary ---")

print(
    f"\nNovaIQ analyzed {total_orders} orders with total revenue "
    f"of INR {total_revenue:,.2f}. "
    f"The average order value was INR {average_order_value:,.2f}. "
    f"The system identified {len(anomalies)} unusual order patterns "
    f"that require further investigation."
)

print("\n========================================")
print("AI BUSINESS INSIGHTS COMPLETED")
print("========================================")