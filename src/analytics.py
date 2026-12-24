import os
import pandas as pd

INPUT_FILE = os.path.join(
    "data",
    "processed",
    "orders_processed.csv"
)

OUTPUT_DIR = os.path.join(
    "data",
    "processed"
)


def load_data():
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"Processed file not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce"
    )

    return df


def create_daily_sales(df):

    daily = (
        df.groupby("order_date")
        .agg(
            orders=("order_id", "count"),
            units_sold=("quantity", "sum"),
            revenue=("revenue", "sum"),
            cost=("cost", "sum"),
            profit=("profit", "sum")
        )
        .reset_index()
        .sort_values("order_date")
    )

    daily["profit_margin"] = (
        daily["profit"]
        / daily["revenue"].replace(0, pd.NA)
        * 100
    )

    return daily


def create_product_performance(df):

    products = (
        df.groupby(
            [
                "product_id",
                "product_name",
                "category"
            ]
        )
        .agg(
            units_sold=("quantity", "sum"),
            revenue=("revenue", "sum"),
            cost=("cost", "sum"),
            profit=("profit", "sum")
        )
        .reset_index()
        .sort_values(
            "revenue",
            ascending=False
        )
    )

    products["profit_margin"] = (
        products["profit"]
        / products["revenue"].replace(0, pd.NA)
        * 100
    )

    return products


def create_customer_performance(df):

    customers = (
        df.groupby(
            [
                "customer_id",
                "customer_name",
                "customer_city",
                "customer_state"
            ]
        )
        .agg(
            total_orders=("order_id", "count"),
            units_purchased=("quantity", "sum"),
            total_revenue=("revenue", "sum"),
            total_profit=("profit", "sum")
        )
        .reset_index()
        .sort_values(
            "total_revenue",
            ascending=False
        )
    )

    customers["profit_margin"] = (
        customers["total_profit"]
        / customers["total_revenue"].replace(0, pd.NA)
        * 100
    )

    return customers


def create_category_performance(df):

    categories = (
        df.groupby("category")
        .agg(
            orders=("order_id", "count"),
            units_sold=("quantity", "sum"),
            revenue=("revenue", "sum"),
            cost=("cost", "sum"),
            profit=("profit", "sum")
        )
        .reset_index()
        .sort_values(
            "revenue",
            ascending=False
        )
    )

    categories["profit_margin"] = (
        categories["profit"]
        / categories["revenue"].replace(0, pd.NA)
        * 100
    )

    return categories


def save_dataset(df, filename):

    path = os.path.join(
        OUTPUT_DIR,
        filename
    )

    df.to_csv(
        path,
        index=False
    )

    return path


def main():

    print("=" * 70)
    print("NovaIQ Analytics Layer")
    print("=" * 70)

    print("\n[1/5] Loading validated processed data...")

    df = load_data()

    print(
        f"Records loaded: {len(df):,}"
    )

    print("\n[2/5] Creating daily sales analytics...")

    daily_sales = create_daily_sales(df)

    daily_path = save_dataset(
        daily_sales,
        "daily_sales.csv"
    )

    print(
        f"Daily sales records: {len(daily_sales):,}"
    )

    print(
        f"Saved: {daily_path}"
    )

    print("\n[3/5] Creating product performance analytics...")

    products = create_product_performance(df)

    product_path = save_dataset(
        products,
        "product_performance.csv"
    )

    print(
        f"Products analysed: {len(products):,}"
    )

    print(
        f"Saved: {product_path}"
    )

    print("\n[4/5] Creating customer performance analytics...")

    customers = create_customer_performance(df)

    customer_path = save_dataset(
        customers,
        "customer_performance.csv"
    )

    print(
        f"Customers analysed: {len(customers):,}"
    )

    print(
        f"Saved: {customer_path}"
    )

    print("\n[5/5] Creating category performance analytics...")

    categories = create_category_performance(df)

    category_path = save_dataset(
        categories,
        "category_performance.csv"
    )

    print(
        f"Categories analysed: {len(categories):,}"
    )

    print(
        f"Saved: {category_path}"
    )

    print("\n" + "=" * 70)
    print("ANALYTICS LAYER STATUS: SUCCESS")
    print("=" * 70)

    print("\nGenerated datasets:")

    print("1. daily_sales.csv")
    print("2. product_performance.csv")
    print("3. customer_performance.csv")
    print("4. category_performance.csv")

    print("\nNovaIQ analytics layer is ready.")
    print("=" * 70)


if __name__ == "__main__":
    main()

