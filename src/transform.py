import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def extract_orders():
    conn = get_connection()

    query = """
        SELECT
            order_id,
            order_date,
            quantity,
            order_status,
            revenue,
            cost,
            profit,
            customer_id,
            customer_name,
            customer_city,
            customer_state,
            product_id,
            product_name,
            category,
            unit_price,
            cost_price
        FROM analytics.order_performance
        ORDER BY order_date, order_id
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    return df


def transform_orders(df):
    df = df.copy()

    # Standardise column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # Convert date
    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce"
    )

    # Convert numeric columns
    numeric_columns = [
        "quantity",
        "revenue",
        "cost",
        "profit",
        "unit_price",
        "cost_price"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Remove exact duplicate records
    df = df.drop_duplicates()

    # Remove records with invalid critical fields
    df = df.dropna(
        subset=[
            "order_id",
            "order_date",
            "quantity",
            "revenue",
            "cost",
            "profit"
        ]
    )

    # Keep only valid quantities
    df = df[df["quantity"] > 0]

    # Recalculate profit for validation
    df["calculated_profit"] = (
        df["revenue"] - df["cost"]
    )

    # Calculate profit difference
    df["profit_difference"] = (
        df["profit"] - df["calculated_profit"]
    )

    # Profit margin
    df["profit_margin"] = (
        df["profit"] /
        df["revenue"].replace(0, pd.NA)
    ) * 100

    # Sort data
    df = df.sort_values(
        ["order_date", "order_id"]
    ).reset_index(drop=True)

    return df


def save_processed_data(df):

    output_path = os.path.join(
        "data",
        "processed",
        "orders_processed.csv"
    )

    df.to_csv(
        output_path,
        index=False
    )

    return output_path


def main():

    print("=" * 60)
    print("NovaIQ Data Transformation Pipeline")
    print("=" * 60)

    print("\n[1/3] Extracting data from PostgreSQL...")

    raw_df = extract_orders()

    print(
        f"Records extracted: {len(raw_df):,}"
    )

    print("\n[2/3] Transforming and validating data...")

    processed_df = transform_orders(
        raw_df
    )

    print(
        f"Records after transformation: "
        f"{len(processed_df):,}"
    )

    print(
        f"Columns generated: "
        f"{len(processed_df.columns)}"
    )

    print("\n[3/3] Saving processed data...")

    output_path = save_processed_data(
        processed_df
    )

    print(
        f"Processed file: {output_path}"
    )

    print("\nTransformation completed successfully.")

    print("\nData quality summary:")

    print(
        f"Duplicate records removed: "
        f"{len(raw_df) - len(raw_df.drop_duplicates()):,}"
    )

    print(
        f"Invalid profit calculations: "
        f"{(processed_df['profit_difference'].abs() > 0.01).sum():,}"
    )

    print(
        f"Average profit margin: "
        f"{processed_df['profit_margin'].mean():.2f}%"
    )

    print("=" * 60)


if __name__ == "__main__":
    main()
