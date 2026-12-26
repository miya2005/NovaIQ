import os
import pandas as pd
import matplotlib.pyplot as plt
import psycopg2
import streamlit as st
from dotenv import load_dotenv
from sklearn.ensemble import IsolationForest
from gemini_assistant import generate_business_response

load_dotenv()

# Load Streamlit Cloud Secrets
try:
    for key in ["DB_HOST", "DB_PORT", "DB_NAME",
                "DB_USER", "DB_PASSWORD",
                "DB_SSLMODE", "GEMINI_API_KEY"]:
        if key in st.secrets:
            os.environ[key] = str(st.secrets[key])
except Exception:
    pass

st.set_page_config(
    page_title="NovaIQ Analytics",
    page_icon="N",
    layout="wide",
    initial_sidebar_state="expanded"
)
# ============================================================
# PROFESSIONAL UI
# ============================================================

st.markdown("""
<style>
    .main {
        background-color: #f6f8fb;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    h1 {
        color: #172033;
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    h2, h3 {
        color: #243047;
        font-weight: 650;
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #e6eaf0;
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 2px 8px rgba(20, 30, 50, 0.05);
    }

    [data-testid="stMetricLabel"] {
        color: #667085;
        font-size: 14px;
    }

    [data-testid="stMetricValue"] {
        color: #172033;
        font-weight: 700;
    }

    .section-card {
        background: white;
        border: 1px solid #e6eaf0;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 2px 8px rgba(20, 30, 50, 0.04);
    }

    .insight-card {
        background: white;
        border-left: 5px solid #2563eb;
        border-radius: 12px;
        padding: 22px;
        border-top: 1px solid #e6eaf0;
        border-right: 1px solid #e6eaf0;
        border-bottom: 1px solid #e6eaf0;
    }

    .status-danger {
        color: #b42318;
        font-weight: 700;
    }

    .status-warning {
        color: #b54708;
        font-weight: 700;
    }

    .status-success {
        color: #027a48;
        font-weight: 700;
    }

    .small-note {
        color: #667085;
        font-size: 13px;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# DATABASE CONNECTION
# ============================================================

@st.cache_resource
def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        sslmode=os.getenv("DB_SSLMODE", "require"),
        connect_timeout=15,
        keepalives=1,
        keepalives_idle=30,
        keepalives_interval=10,
        keepalives_count=5
    )


@st.cache_data(ttl=60)
def run_query(query):
    conn = None
    try:
        conn = get_connection()
        return pd.read_sql_query(query, conn)
    finally:
        if conn is not None:
            conn.close()

# ============================================================
# PAGE HEADER
# ============================================================

st.title("NovaIQ Analytics Dashboard")
st.caption("AI-ready Business Intelligence, Data Engineering and Analytics Platform")

st.markdown(
    '<div class="small-note">Business performance monitoring and AI-assisted decision support</div>',
    unsafe_allow_html=True
)

st.divider()


# ============================================================
# SUMMARY KPIs
# ============================================================

summary = run_query("""
    SELECT
        COUNT(*) AS orders,
        COALESCE(SUM(quantity), 0) AS units,
        COALESCE(SUM(revenue), 0) AS revenue,
        COALESCE(SUM(cost), 0) AS cost,
        COALESCE(SUM(profit), 0) AS profit
    FROM analytics.order_performance
""")

orders = int(summary.iloc[0]["orders"])
units = int(summary.iloc[0]["units"])
revenue = float(summary.iloc[0]["revenue"])
cost = float(summary.iloc[0]["cost"])
profit = float(summary.iloc[0]["profit"])

margin = (profit / revenue * 100) if revenue else 0


st.subheader("Executive Summary")

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

with kpi1:
    st.metric("Orders", f"{orders:,}")

with kpi2:
    st.metric("Units Sold", f"{units:,}")

with kpi3:
    st.metric("Revenue", f"₹{revenue:,.0f}")

with kpi4:
    st.metric("Profit", f"₹{profit:,.0f}")

with kpi5:
    st.metric("Profit Margin", f"{margin:.1f}%")

st.divider()


# ============================================================
# SALES OVERVIEW
# ============================================================

st.subheader("Sales Performance")
st.caption("Daily revenue and profit movement across the available sales period.")

daily_sales = run_query("""
    SELECT
        order_date,
        orders,
        units_sold,
        revenue,
        cost,
        profit
    FROM analytics.daily_sales
    ORDER BY order_date
""")

daily_sales["order_date"] = pd.to_datetime(
    daily_sales["order_date"]
)

sales_col1, sales_col2 = st.columns(2)

with sales_col1:

    st.markdown("### Daily Revenue")

    fig, ax = plt.subplots(figsize=(10, 4.5))

    ax.plot(
        daily_sales["order_date"],
        daily_sales["revenue"],
        marker="o",
        linewidth=2
    )

    ax.set_xlabel("Date")
    ax.set_ylabel("Revenue (₹)")
    ax.grid(axis="y", alpha=0.20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.autofmt_xdate()
    plt.tight_layout()

    st.pyplot(fig, width="stretch")
    plt.close(fig)


with sales_col2:

    st.markdown("### Daily Profit")

    fig, ax = plt.subplots(figsize=(10, 4.5))

    ax.plot(
        daily_sales["order_date"],
        daily_sales["profit"],
        marker="o",
        linewidth=2
    )

    ax.set_xlabel("Date")
    ax.set_ylabel("Profit (₹)")
    ax.grid(axis="y", alpha=0.20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.autofmt_xdate()
    plt.tight_layout()

    st.pyplot(fig, width="stretch")
    plt.close(fig)


# ============================================================
# PRODUCT PERFORMANCE
# ============================================================

st.subheader("Product Performance")
st.caption("Revenue and profit contribution by product.")

products = run_query("""
    SELECT
        product_id,
        product_name,
        category,
        units_sold,
        revenue,
        cost,
        profit
    FROM analytics.product_performance
    ORDER BY revenue DESC
""")

product_col1, product_col2 = st.columns(2)

with product_col1:

    st.markdown("### Revenue by Product")

    product_chart = products.sort_values(
        "revenue",
        ascending=True
    )

    fig, ax = plt.subplots(figsize=(10, 5.5))

    ax.barh(
        product_chart["product_name"],
        product_chart["revenue"]
    )

    ax.set_xlabel("Revenue (₹)")
    ax.grid(axis="x", alpha=0.20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()

    st.pyplot(fig, width="stretch")
    plt.close(fig)


with product_col2:

    st.markdown("### Profit by Product")

    profit_chart = products.sort_values(
        "profit",
        ascending=True
    )

    fig, ax = plt.subplots(figsize=(10, 5.5))

    ax.barh(
        profit_chart["product_name"],
        profit_chart["profit"]
    )

    ax.set_xlabel("Profit (₹)")
    ax.grid(axis="x", alpha=0.20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()

    st.pyplot(fig, width="stretch")
    plt.close(fig)


with st.expander("View Product Data"):

    st.dataframe(
        products,
        width="stretch",
        hide_index=True
    )


# ============================================================
# INVENTORY RISK
# ============================================================

st.subheader("Inventory Risk")
st.caption("Current stock position and products requiring attention.")

inventory = run_query("""
    SELECT
        product_id,
        product_name,
        category,
        supplier_id,
        supplier_name,
        stock_quantity,
        reorder_level,
        inventory_status
    FROM analytics.inventory_risk
    ORDER BY
        CASE inventory_status
            WHEN 'REORDER' THEN 1
            WHEN 'WATCH' THEN 2
            ELSE 3
        END,
        stock_quantity
""")

reorder_count = int(
    (inventory["inventory_status"] == "REORDER").sum()
)

watch_count = int(
    (inventory["inventory_status"] == "WATCH").sum()
)

healthy_count = int(
    (inventory["inventory_status"] == "HEALTHY").sum()
)

inv1, inv2, inv3 = st.columns(3)

with inv1:
    st.metric("Reorder Required", reorder_count)

with inv2:
    st.metric("Monitor", watch_count)

with inv3:
    st.metric("Healthy Stock", healthy_count)


inventory_col1, inventory_col2 = st.columns(2)

with inventory_col1:

    st.markdown("### Inventory Status Distribution")

    inventory_counts = inventory["inventory_status"].value_counts()

    fig, ax = plt.subplots(figsize=(8, 4))

    ax.bar(
        inventory_counts.index,
        inventory_counts.values
    )

    ax.set_ylabel("Products")
    ax.grid(axis="y", alpha=0.20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()

    st.pyplot(fig, width="stretch")
    plt.close(fig)


with inventory_col2:

    st.markdown("### Stock vs Reorder Level")

    inventory_plot = inventory.sort_values(
        "stock_quantity",
        ascending=True
    )

    fig, ax = plt.subplots(figsize=(8, 4))

    ax.barh(
        inventory_plot["product_name"],
        inventory_plot["stock_quantity"]
    )

    ax.set_xlabel("Stock Quantity")
    ax.grid(axis="x", alpha=0.20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()

    st.pyplot(fig, width="stretch")
    plt.close(fig)


with st.expander("View Inventory Data"):

    st.dataframe(
        inventory,
        width="stretch",
        hide_index=True
    )


# ============================================================
# DELIVERY PERFORMANCE
# ============================================================

st.subheader("Delivery Performance")
st.caption("Shipment status and operational delivery performance.")

deliveries = run_query("""
    SELECT
        delivery_id,
        order_id,
        warehouse_name,
        courier_partner,
        dispatch_date,
        expected_delivery_date,
        actual_delivery_date,
        delivery_status,
        delay_days,
        delivery_city,
        delivery_performance
    FROM analytics.delivery_performance
    ORDER BY delay_days DESC
""")

delayed_count = int(
    (deliveries["delivery_performance"] == "DELAYED").sum()
)

on_time_count = int(
    (deliveries["delivery_performance"] == "ON_TIME").sum()
)

total_deliveries = len(deliveries)

delivery_rate = (
    on_time_count / total_deliveries * 100
    if total_deliveries
    else 0
)

del1, del2, del3 = st.columns(3)

with del1:
    st.metric("Delayed Shipments", delayed_count)

with del2:
    st.metric("On-Time Shipments", on_time_count)

with del3:
    st.metric("On-Time Rate", f"{delivery_rate:.1f}%")


delivery_col1, delivery_col2 = st.columns(2)

with delivery_col1:

    st.markdown("### Delivery Status")

    delivery_counts = deliveries[
        "delivery_performance"
    ].value_counts()

    fig, ax = plt.subplots(figsize=(8, 4))

    ax.bar(
        delivery_counts.index,
        delivery_counts.values
    )

    ax.set_ylabel("Shipments")
    ax.grid(axis="y", alpha=0.20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()

    st.pyplot(fig, width="stretch")
    plt.close(fig)


with delivery_col2:

    st.markdown("### Delay Days by Shipment")

    delay_plot = deliveries.sort_values(
        "delay_days",
        ascending=True
    )

    fig, ax = plt.subplots(figsize=(8, 4))

    ax.barh(
        delay_plot["delivery_id"].astype(str),
        delay_plot["delay_days"]
    )

    ax.set_xlabel("Delay Days")
    ax.grid(axis="x", alpha=0.20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()

    st.pyplot(fig, width="stretch")
    plt.close(fig)


with st.expander("View Delivery Data"):

    st.dataframe(
        deliveries,
        width="stretch",
        hide_index=True
    )


# ============================================================
# CUSTOMER ANALYTICS
# ============================================================

st.subheader("Customer Analytics")
st.caption("Customer revenue, order activity and contribution.")

customers = run_query("""
    SELECT
        customer_id,
        customer_name,
        city,
        state,
        country,
        total_orders,
        units_purchased,
        total_revenue,
        total_profit
    FROM analytics.customer_performance
    ORDER BY total_revenue DESC
""")

customer_col1, customer_col2 = st.columns(2)

with customer_col1:

    st.markdown("### Revenue by Customer")

    customer_chart = customers.sort_values(
        "total_revenue",
        ascending=True
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.barh(
        customer_chart["customer_name"],
        customer_chart["total_revenue"]
    )

    ax.set_xlabel("Revenue (₹)")
    ax.grid(axis="x", alpha=0.20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()

    st.pyplot(fig, width="stretch")
    plt.close(fig)


with customer_col2:

    st.markdown("### Customer Profit")

    customer_profit_chart = customers.sort_values(
        "total_profit",
        ascending=True
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.barh(
        customer_profit_chart["customer_name"],
        customer_profit_chart["total_profit"]
    )

    ax.set_xlabel("Profit (₹)")
    ax.grid(axis="x", alpha=0.20)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()

    st.pyplot(fig, width="stretch")
    plt.close(fig)


with st.expander("View Customer Data"):

    st.dataframe(
        customers,
        width="stretch",
        hide_index=True
    )


# ============================================================
# AI ANOMALY DETECTION
# ============================================================

st.subheader("AI Anomaly Detection")

st.caption(
    "Isolation Forest identifies unusual daily sales patterns "
    "using orders, units, revenue, cost and profit."
)

anomalies = pd.DataFrame()

try:

    anomaly_df = daily_sales.copy()

    if len(anomaly_df) >= 5:

        anomaly_features = anomaly_df[
            [
                "orders",
                "units_sold",
                "revenue",
                "cost",
                "profit"
            ]
        ].copy()

        anomaly_model = IsolationForest(
            contamination=0.15,
            random_state=42
        )

        anomaly_df["prediction"] = (
            anomaly_model.fit_predict(anomaly_features)
        )

        anomaly_df["status"] = anomaly_df[
            "prediction"
        ].map({
            1: "NORMAL",
            -1: "ANOMALY"
        })

        anomalies = anomaly_df[
            anomaly_df["status"] == "ANOMALY"
        ].copy()

        normal_days = len(anomaly_df) - len(anomalies)

        ai1, ai2, ai3 = st.columns(3)

        with ai1:
            st.metric(
                "AI Anomalies",
                len(anomalies)
            )

        with ai2:
            st.metric(
                "Normal Days",
                normal_days
            )

        with ai3:
            st.metric(
                "Days Analysed",
                len(anomaly_df)
            )

        if len(anomalies) > 0:

            st.markdown("### Detected Unusual Sales Days")

            display_anomalies = anomalies[
                [
                    "order_date",
                    "orders",
                    "units_sold",
                    "revenue",
                    "cost",
                    "profit",
                    "status"
                ]
            ].copy()

            st.dataframe(
                display_anomalies,
                width="stretch",
                hide_index=True
            )

            st.warning(
                f"AI detected {len(anomalies)} unusual sales day(s). "
                "These records should be reviewed by the business team."
            )

        else:

            st.success(
                "No unusual sales patterns detected."
            )

    else:

        st.warning(
            "Not enough historical data for anomaly detection."
        )

except Exception as e:

    st.error(
        f"AI anomaly detection failed: {e}"
    )


# ============================================================
# BUSINESS INSIGHTS
# ============================================================

st.subheader("NovaIQ Business Insights")

top_product = products.iloc[0]["product_name"]
top_product_revenue = float(
    products.iloc[0]["revenue"]
)

top_customer = customers.iloc[0]["customer_name"]
top_customer_revenue = float(
    customers.iloc[0]["total_revenue"]
)

highest_risk = inventory[
    inventory["inventory_status"] == "REORDER"
]

if len(highest_risk) > 0:
    risk_product = highest_risk.iloc[0]["product_name"]
else:
    risk_product = "No immediate inventory risk"


# ============================================================
# BUSINESS INSIGHTS
# ============================================================


bi1, bi2, bi3 = st.columns(3)

with bi1:
    st.metric(
        "Revenue",
        f"₹{revenue:,.0f}"
    )

with bi2:
    st.metric(
        "Profit",
        f"₹{profit:,.0f}"
    )

with bi3:
    st.metric(
        "Profit Margin",
        f"{margin:.1f}%"
    )

st.markdown("### Business Performance")

bp1, bp2 = st.columns(2)

with bp1:
    st.info(
        f"**Top Revenue Product**\n\n"
        f"{top_product} — ₹{top_product_revenue:,.0f}"
    )

    st.info(
        f"**Top Customer**\n\n"
        f"{top_customer} — ₹{top_customer_revenue:,.0f}"
    )

with bp2:
    st.warning(
        f"**Inventory Attention**\n\n"
        f"{risk_product}"
    )

    st.success(
        f"**Delivery Performance**\n\n"
        f"{delayed_count} delayed · {on_time_count} on time"
    )

st.markdown("### Operational Intelligence")

oi1, oi2 = st.columns(2)

with oi1:
    st.metric(
        "AI Anomalies",
        len(anomalies)
    )

with oi2:
    st.metric(
        "Days Analysed",
        len(daily_sales)
    )

st.caption(
    "AI-assisted monitoring for business decision support."
)

# ============================================================
# ============================================================
# ============================================================
# ```python
# ============================================================
# DATA QUALITY & PIPELINE MONITORING
# ============================================================

st.markdown("---")

st.header("Data Quality & Pipeline Monitoring")

st.caption(
    "Automated validation of NovaIQ processed datasets for "
    "completeness, consistency and reliability."
)


processed_files = {
    "Orders": "orders_processed.csv",
    "Daily Sales": "daily_sales.csv",
    "Product Performance": "product_performance.csv",
    "Customer Performance": "customer_performance.csv",
    "Category Performance": "category_performance.csv",
    "Inventory": "inventory_clean.csv",
    "Deliveries": "deliveries_clean.csv"
}


quality_results = []


for dataset_name, filename in processed_files.items():

    file_path = os.path.join(
        "data",
        "processed",
        filename
    )

    if not os.path.exists(file_path):

        quality_results.append({
            "Dataset": dataset_name,
            "Status": "Missing",
            "Quality Score": 0.0,
            "Rows": 0,
            "Columns": 0,
            "Missing Values": 0,
            "Duplicates": 0,
            "Negative Values": 0,
            "Issues": 1,
            "Issue Details": "File missing"
        })

        continue


    try:

        temp_df = pd.read_csv(file_path)

        rows = len(temp_df)

        columns = len(temp_df.columns)


        # ----------------------------------------------------
        # MISSING VALUE CHECK
        # ----------------------------------------------------

        missing_values = int(
            temp_df.isna().sum().sum()
        )


        # ----------------------------------------------------
        # EXPECTED MISSING DELIVERY DATES
        # In Transit shipments legitimately have no
        # actual_delivery_date yet.
        # ----------------------------------------------------

        valid_expected_missing = 0

        if (
            dataset_name == "Deliveries"
            and "delivery_status" in temp_df.columns
            and "actual_delivery_date" in temp_df.columns
        ):

            valid_expected_missing = int(
                (
                    temp_df["delivery_status"].eq("In Transit")
                    & temp_df["actual_delivery_date"].isna()
                ).sum()
            )


        # Remove only valid expected missing values

        missing_values = max(
            0,
            missing_values - valid_expected_missing
        )


        # ----------------------------------------------------
        # DUPLICATE CHECK
        # ----------------------------------------------------

        duplicate_rows = int(
            temp_df.duplicated().sum()
        )


        # ----------------------------------------------------
        # NEGATIVE NUMERIC VALUE CHECK
        # ----------------------------------------------------

        numeric_columns = temp_df.select_dtypes(
            include="number"
        ).columns


        negative_values = 0


        for column in numeric_columns:

            negative_values += int(
                (temp_df[column] < 0).sum()
            )


        # ----------------------------------------------------
        # ISSUE COLLECTION
        # ----------------------------------------------------

        issues = []


        if rows == 0:

            issues.append(
                "Empty dataset"
            )


        if missing_values > 0:

            issues.append(
                f"{missing_values} missing value(s)"
            )


        if duplicate_rows > 0:

            issues.append(
                f"{duplicate_rows} duplicate row(s)"
            )


        if negative_values > 0:

            issues.append(
                f"{negative_values} negative numeric value(s)"
            )


        # ----------------------------------------------------
        # QUALITY SCORE
        # ----------------------------------------------------

        issue_count = len(issues)

        total_checks = 4


        quality_score = max(
            0.0,
            round(
                (
                    (total_checks - issue_count)
                    / total_checks
                ) * 100,
                1
            )
        )


        # ----------------------------------------------------
        # STATUS
        # ----------------------------------------------------

        if issue_count == 0:

            status = "Healthy"

            issue_details = (
                "No quality issues detected."
            )


        elif quality_score >= 75:

            status = "Monitor"

            issue_details = "; ".join(
                issues
            )


        else:

            status = "Attention"

            issue_details = "; ".join(
                issues
            )


        # ----------------------------------------------------
        # SAVE RESULT
        # ----------------------------------------------------

        quality_results.append({

            "Dataset": dataset_name,

            "Status": status,

            "Quality Score": quality_score,

            "Rows": rows,

            "Columns": columns,

            "Missing Values": missing_values,

            "Duplicates": duplicate_rows,

            "Negative Values": negative_values,

            "Issues": issue_count,

            "Issue Details": issue_details
        })


    except Exception as e:

        quality_results.append({

            "Dataset": dataset_name,

            "Status": "Error",

            "Quality Score": 0.0,

            "Rows": 0,

            "Columns": 0,

            "Missing Values": 0,

            "Duplicates": 0,

            "Negative Values": 0,

            "Issues": 1,

            "Issue Details": f"Read error: {str(e)}"
        })


# ============================================================
# QUALITY SUMMARY
# ============================================================

quality_df = pd.DataFrame(
    quality_results
)


healthy_count = int(
    (
        quality_df["Status"] == "Healthy"
    ).sum()
)


monitor_count = int(
    (
        quality_df["Status"] == "Monitor"
    ).sum()
)


attention_count = int(
    quality_df["Status"].isin(
        [
            "Attention",
            "Error",
            "Missing"
        ]
    ).sum()
)


problem_count = int(
    (
        quality_df["Status"] != "Healthy"
    ).sum()
)


total_rows = int(
    quality_df["Rows"].sum()
)


average_quality = float(
    quality_df["Quality Score"].mean()
)


# ============================================================
# QUALITY KPI CARDS
# ============================================================

dq1, dq2, dq3, dq4 = st.columns(4)


with dq1:

    st.metric(
        "Healthy Datasets",
        healthy_count
    )


with dq2:

    st.metric(
        "Datasets to Monitor",
        monitor_count
    )


with dq3:

    st.metric(
        "Attention Required",
        attention_count
    )


with dq4:

    st.metric(
        "Overall Quality",
        f"{average_quality:.1f}%"
    )


# ============================================================
# DATASET QUALITY TABLE
# ============================================================

st.subheader("Dataset Quality")


display_df = quality_df.copy()


display_df["Status"] = display_df[
    "Status"
].map(
    lambda x:
        "✓ Healthy"
        if x == "Healthy"
        else (
            "⚠ Monitor"
            if x == "Monitor"
            else f"✕ {x}"
        )
)


st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)


# ============================================================
# QUALITY DIAGNOSTICS
# ============================================================

st.subheader("Quality Diagnostics")


diag1, diag2, diag3, diag4 = st.columns(4)


with diag1:

    total_missing = int(
        quality_df["Missing Values"].sum()
    )

    st.metric(
        "Missing Values",
        f"{total_missing:,}"
    )


with diag2:

    total_duplicates = int(
        quality_df["Duplicates"].sum()
    )

    st.metric(
        "Duplicate Rows",
        f"{total_duplicates:,}"
    )


with diag3:

    total_negative = int(
        quality_df["Negative Values"].sum()
    )

    st.metric(
        "Negative Values",
        f"{total_negative:,}"
    )


with diag4:

    total_issues = int(
        quality_df["Issues"].sum()
    )

    st.metric(
        "Quality Issues",
        total_issues
    )


# ============================================================
# QUALITY ISSUE DETAILS
# ============================================================

problem_df = quality_df[
    quality_df["Status"] != "Healthy"
].copy()


if len(problem_df) > 0:

    st.subheader("⚠ Data Quality Issues")


    for _, row in problem_df.iterrows():

        st.warning(
            f"{row['Dataset']} — "
            f"{row['Issue Details']} "
            f"(Quality Score: "
            f"{row['Quality Score']:.1f}%)"
        )


else:

    st.success(
        "Data quality validation passed. "
        "All configured datasets are healthy."
    )


st.caption(
    "Checks file availability, readability, empty datasets, "
    "missing values, duplicate rows and negative numeric values. "
    "Expected missing delivery dates for In Transit shipments "
    "are treated as valid."
)


# ============================================================
# FOOTER
# ============================================================

st.divider()


st.caption(
    "NovaIQ | Data Engineering + Analytics + AI Business Intelligence"
)

# ============================================================
# AI BUSINESS RECOMMENDATIONS
# ============================================================

st.subheader("AI Business Recommendations")

st.caption(
    "Rule-based business intelligence generated from current "
    "sales, inventory and delivery metrics."
)

recommendations = []

# Sales recommendation
if margin < 20:
    recommendations.append(
        ("HIGH",
         "Profit margin is below 20%. Review product pricing "
         "and operating costs.")
    )
elif margin < 35:
    recommendations.append(
        ("MEDIUM",
         "Profit margin is moderate. Review high-cost products "
         "for possible margin improvement.")
    )
else:
    recommendations.append(
        ("LOW",
         "Overall profit margin is healthy based on the current "
         "sales dataset.")
    )

# Inventory recommendation
if reorder_count > 0:
    recommendations.append(
        ("HIGH",
         f"{reorder_count} product(s) require immediate stock "
         "reordering. Review inventory before stock-outs occur.")
    )

if watch_count > 0:
    recommendations.append(
        ("MEDIUM",
         f"{watch_count} product(s) are approaching their reorder "
         "level and should be monitored.")
    )

# Delivery recommendation
if delivery_rate < 80:
    recommendations.append(
        ("HIGH",
         f"On-time delivery rate is {delivery_rate:.1f}%. "
         "Review delayed shipments, courier partners and "
         "warehouse processing.")
    )
elif delivery_rate < 90:
    recommendations.append(
        ("MEDIUM",
         f"On-time delivery rate is {delivery_rate:.1f}%. "
         "There is room to improve delivery reliability.")
    )
else:
    recommendations.append(
        ("LOW",
         f"On-time delivery rate is {delivery_rate:.1f}%. "
         "Delivery performance is currently stable.")
    )

# AI anomaly recommendation
if len(anomalies) > 0:
    recommendations.append(
        ("MEDIUM",
         f"AI detected {len(anomalies)} unusual sales day(s). "
         "Review these dates for abnormal revenue, order volume "
         "or cost behaviour.")
    )

# Display recommendations
for priority, message in recommendations:

    if priority == "HIGH":
        st.error(f"🔴 HIGH PRIORITY — {message}")

    elif priority == "MEDIUM":
        st.warning(f"🟡 MEDIUM PRIORITY — {message}")

    else:
        st.success(f"🟢 LOW PRIORITY — {message}")


# ============================================================
# NOVAIQ GEMINI AI BUSINESS ASSISTANT
# ============================================================

st.divider()
st.subheader("NovaIQ Gemini AI Business Assistant")
st.caption("Ask questions about your verified business performance.")

gemini_metrics = {
    "orders": orders,
    "revenue_inr": revenue,
    "profit_inr": profit,
    "profit_margin_percent": margin,
    "inventory_reorder_count": reorder_count,
    "inventory_watch_count": watch_count,
    "on_time_delivery_rate_percent": delivery_rate,
    "sales_anomaly_count": len(anomalies)
}

gemini_question = st.text_area(
    "Ask NovaIQ AI",
    placeholder="Example: How can I improve my profit margin?"
)

if st.button("Generate AI Business Analysis"):
    with st.spinner("Gemini is analysing your business metrics..."):
        gemini_result = generate_business_response(
            gemini_metrics,
            gemini_question.strip() or None
        )
    st.markdown("### Gemini Analysis")
    st.write(gemini_result)
