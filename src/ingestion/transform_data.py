import os
import pandas as pd

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")


def clean_dataframe(df):
    # Remove completely empty rows
    df = df.dropna(how="all")

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Clean column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    return df


def transform_table(table_name):
    input_path = os.path.join(
        RAW_DIR,
        f"{table_name}.csv"
    )

    output_path = os.path.join(
        PROCESSED_DIR,
        f"{table_name}_clean.csv"
    )

    df = pd.read_csv(input_path)

    original_rows = len(df)

    df = clean_dataframe(df)

    final_rows = len(df)

    df.to_csv(output_path, index=False)

    print(
        f"{table_name}: "
        f"{original_rows} rows -> "
        f"{final_rows} clean rows"
    )


if __name__ == "__main__":

    os.makedirs(PROCESSED_DIR, exist_ok=True)

    tables = [
        "customers",
        "products",
        "orders",
        "inventory",
        "suppliers",
        "deliveries"
    ]

    print("=" * 60)
    print("NovaIQ DATA TRANSFORMATION")
    print("=" * 60)

    for table in tables:
        transform_table(table)

    print("=" * 60)
    print("Transformation completed successfully.")
    print("=" * 60)