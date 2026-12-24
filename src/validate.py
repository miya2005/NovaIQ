import pandas as pd
import os

INPUT_FILE = os.path.join(
    "data",
    "processed",
    "orders_processed.csv"
)

print("=" * 60)
print("NovaIQ Data Quality Validation")
print("=" * 60)

if not os.path.exists(INPUT_FILE):
    print(f"\nERROR: File not found: {INPUT_FILE}")
    raise SystemExit(1)

df = pd.read_csv(INPUT_FILE)

print(f"\nRecords loaded: {len(df):,}")

checks = {}

# 1. Duplicate orders
checks["Duplicate Orders"] = (
    df["order_id"].duplicated().sum() == 0
)

# 2. Missing critical values
critical_columns = [
    "order_id",
    "order_date",
    "quantity",
    "revenue",
    "cost",
    "profit"
]

checks["Missing Critical Values"] = (
    df[critical_columns].isnull().sum().sum() == 0
)

# 3. Invalid quantities
checks["Invalid Quantities"] = (
    (df["quantity"] <= 0).sum() == 0
)

# 4. Invalid revenue
checks["Invalid Revenue"] = (
    (df["revenue"] < 0).sum() == 0
)

# 5. Invalid cost
checks["Invalid Cost"] = (
    (df["cost"] < 0).sum() == 0
)

# 6. Profit calculation validation
calculated_profit = df["revenue"] - df["cost"]

checks["Invalid Profit Calculations"] = (
    (abs(df["profit"] - calculated_profit) > 0.01).sum() == 0
)

# 7. Invalid dates
checks["Invalid Dates"] = (
    pd.to_datetime(
        df["order_date"],
        errors="coerce"
    ).isnull().sum() == 0
)

print("\nData Quality Checks")
print("-" * 60)

all_passed = True

for check_name, passed in checks.items():

    if passed:
        print(f"[PASS] {check_name}")
    else:
        print(f"[FAIL] {check_name}")
        all_passed = False

print("\n" + "=" * 60)

if all_passed:
    print("PIPELINE STATUS: HEALTHY")
    print("All automated data quality checks passed.")
else:
    print("PIPELINE STATUS: FAILED")
    print("One or more data quality checks failed.")

print("=" * 60)

print("\nDataset Summary")
print("-" * 60)
print(f"Orders        : {len(df):,}")
print(f"Columns       : {len(df.columns):,}")
print(f"Revenue       : ₹{df['revenue'].sum():,.2f}")
print(f"Profit        : ₹{df['profit'].sum():,.2f}")
print(
    f"Average Margin: "
    f"{df['profit_margin'].mean():.2f}%"
)

if not all_passed:
    raise SystemExit(1)
