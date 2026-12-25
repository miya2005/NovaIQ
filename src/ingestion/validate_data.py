import os
import pandas as pd

PROCESSED_DIR = os.path.join("data", "processed")


def load_table(table_name):
    path = os.path.join(
        PROCESSED_DIR,
        f"{table_name}_clean.csv"
    )
    return pd.read_csv(path)


def check_nulls(df, table_name, allowed_null_columns=None):

    allowed_null_columns = allowed_null_columns or []

    invalid_columns = []

    for column in df.columns:

        null_count = int(df[column].isnull().sum())

        if null_count > 0 and column not in allowed_null_columns:
            invalid_columns.append(
                f"{column} ({null_count})"
            )

    if not invalid_columns:
        print(f"PASS  {table_name}: missing-value rules passed")
        return True

    print(
        f"FAIL  {table_name}: unexpected missing values -> "
        f"{', '.join(invalid_columns)}"
    )

    return False


def check_duplicates(df, table_name):

    duplicate_count = int(df.duplicated().sum())

    if duplicate_count == 0:
        print(f"PASS  {table_name}: no duplicate rows")
        return True

    print(
        f"FAIL  {table_name}: "
        f"{duplicate_count} duplicate rows"
    )

    return False


def check_positive_values(df, column, table_name):

    if column not in df.columns:
        print(f"SKIP  {table_name}: {column} not found")
        return True

    invalid = int((df[column] < 0).sum())

    if invalid == 0:
        print(
            f"PASS  {table_name}: "
            f"{column} has no negative values"
        )
        return True

    print(
        f"FAIL  {table_name}: "
        f"{column} has {invalid} negative values"
    )

    return False


def main():

    print("=" * 60)
    print("NovaIQ DATA QUALITY VALIDATION")
    print("=" * 60)

    results = []

    null_rules = {
        "customers": [],
        "products": [],
        "orders": [],
        "inventory": [],
        "suppliers": [
            "lead_time_days",
            "rating"
        ],
        "deliveries": [
            "actual_delivery_date"
        ]
    }

    tables = list(null_rules.keys())

    for table in tables:

        df = load_table(table)

        results.append(
            check_nulls(
                df,
                table,
                null_rules[table]
            )
        )

        results.append(
            check_duplicates(
                df,
                table
            )
        )

    print("\nBUSINESS DATA CHECKS")
    print("-" * 60)

    products = load_table("products")
    orders = load_table("orders")
    inventory = load_table("inventory")

    results.append(
        check_positive_values(
            products,
            "unit_price",
            "products"
        )
    )

    results.append(
        check_positive_values(
            products,
            "cost_price",
            "products"
        )
    )

    results.append(
        check_positive_values(
            orders,
            "quantity",
            "orders"
        )
    )

    results.append(
        check_positive_values(
            inventory,
            "stock_quantity",
            "inventory"
        )
    )

    print("\nVALIDATION SUMMARY")
    print("-" * 60)

    if all(results):

        print("VALIDATION STATUS: PASSED")
        print(
            "NovaIQ processed data passed "
            "all applicable quality checks."
        )

    else:

        print("VALIDATION STATUS: FAILED")
        print(
            "One or more data-quality checks failed."
        )

    print("=" * 60)


if __name__ == "__main__":
    main()
