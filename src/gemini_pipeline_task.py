from dotenv import load_dotenv
import pandas as pd
from db_connection import get_connection
from gemini_assistant import generate_business_response

load_dotenv()

print("\n=== NovaIQ Gemini Business Analysis Started ===")

conn = get_connection()

query = """
SELECT
    COUNT(*) AS total_orders,
    COALESCE(SUM(total_amount), 0) AS revenue_inr,
    COALESCE(AVG(total_amount), 0) AS average_order_value_inr
FROM public.orders;
"""

metrics_df = pd.read_sql(query, conn)
conn.close()

metrics = metrics_df.iloc[0].to_dict()

anomaly_file = "novaiq_anomaly_results.csv"
anomalies_df = pd.read_csv(anomaly_file)

anomaly_count = int(
    (anomalies_df["anomaly_label"] == "Anomaly").sum()
)

metrics["total_orders"] = int(metrics["total_orders"])
metrics["revenue_inr"] = float(metrics["revenue_inr"])
metrics["average_order_value_inr"] = float(
    metrics["average_order_value_inr"]
)
metrics["anomalies"] = anomaly_count

print("\nVerified Metrics:")
print(metrics)

response = generate_business_response(
    metrics,
    "Analyze NovaIQ business performance. Identify possible risks, "
    "data limitations, and practical recommendations."
)

if response.startswith("Gemini AI error:") or response.startswith(
    "GEMINI_API_KEY missing"
):
    raise RuntimeError(response)

with open("gemini_business_insights.txt", "w", encoding="utf-8") as file:
    file.write(response)

print("\n=== GEMINI BUSINESS ANALYSIS ===")
print(response)

print("\nGemini report saved: gemini_business_insights.txt")
print("=== Gemini Business Analysis Completed ===")
