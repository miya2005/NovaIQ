import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

VALID_SALES_STATUSES = (
    "Delivered",
    "Shipped",
    "Processing"
)

EXCLUDED_STATUSES = (
    "Cancelled",
    "Returned"
)


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


conn = get_connection()
cur = conn.cursor()


print()
print("=" * 60)
print("NovaIQ - PHASE 9 BUSINESS LOGIC VALIDATION")
print("=" * 60)


# ----------------------------------------------------------
# 1. ORDER STATUS DISTRIBUTION
# ----------------------------------------------------------

cur.execute("""
    SELECT
        order_status,
        COUNT(*) AS order_count,
        COALESCE(SUM(quantity), 0) AS units,
        COALESCE(SUM(total_amount), 0) AS amount
    FROM public.orders
    GROUP BY order_status
    ORDER BY order_status;
""")

status_rows = cur.fetchall()

print()
print("ORDER STATUS DISTRIBUTION")
print("-" * 60)

for status, count, units, amount in status_rows:
    print(
        f"{status:<15} "
        f"Orders: {count:<3} "
        f"Units: {units:<3} "
        f"Amount: ₹{float(amount):,.2f}"
    )


# ----------------------------------------------------------
# 2. CURRENT / OLD BUSINESS LOGIC
# ----------------------------------------------------------

cur.execute("""
    SELECT
        COUNT(DISTINCT order_id),
        COALESCE(SUM(quantity), 0),
        COALESCE(
            SUM(quantity * p.unit_price),
            0
        ),
        COALESCE(
            SUM(
                quantity *
                (p.unit_price - p.cost_price)
            ),
            0
        )
    FROM public.orders o
    JOIN public.products p
        ON o.product_id = p.product_id;
""")

old_kpis = cur.fetchone()


# ----------------------------------------------------------
# 3. VALIDATED BUSINESS LOGIC
# ----------------------------------------------------------

cur.execute("""
    SELECT
        COUNT(DISTINCT o.order_id),
        COALESCE(SUM(o.quantity), 0),
        COALESCE(
            SUM(o.quantity * p.unit_price),
            0
        ),
        COALESCE(
            SUM(
                o.quantity *
                (p.unit_price - p.cost_price)
            ),
            0
        )
    FROM public.orders o
    JOIN public.products p
        ON o.product_id = p.product_id
    WHERE o.order_status IN (
        'Delivered',
        'Shipped',
        'Processing'
    );
""")

new_kpis = cur.fetchone()


print()
print("BUSINESS KPI VALIDATION")
print("-" * 60)

labels = [
    "Orders",
    "Units Sold",
    "Revenue",
    "Profit"
]

for index, label in enumerate(labels):

    old_value = old_kpis[index]
    new_value = new_kpis[index]

    if index >= 2:
        old_display = f"₹{float(old_value):,.2f}"
        new_display = f"₹{float(new_value):,.2f}"
    else:
        old_display = str(old_value)
        new_display = str(new_value)

    print(f"{label:<15} Old: {old_display:<15} "
          f"Validated: {new_display}")


# ----------------------------------------------------------
# 4. CANCELLED + RETURNED CHECK
# ----------------------------------------------------------

cur.execute("""
    SELECT
        COUNT(*),
        COALESCE(SUM(quantity), 0),
        COALESCE(SUM(quantity * p.unit_price), 0),
        COALESCE(
            SUM(
                quantity *
                (p.unit_price - p.cost_price)
            ),
            0
        )
    FROM public.orders o
    JOIN public.products p
        ON o.product_id = p.product_id
    WHERE o.order_status IN (
        'Cancelled',
        'Returned'
    );
""")

excluded = cur.fetchone()


print()
print("EXCLUDED TRANSACTIONS")
print("-" * 60)

print(f"Orders excluded : {excluded[0]}")
print(f"Units excluded  : {excluded[1]}")
print(f"Revenue excluded: ₹{float(excluded[2]):,.2f}")
print(f"Profit excluded : ₹{float(excluded[3]):,.2f}")


# ----------------------------------------------------------
# 5. INVENTORY VALIDATION
# ----------------------------------------------------------

cur.execute("""
    SELECT
        COUNT(*),
        COUNT(*) FILTER (
            WHERE stock_quantity < 0
        ),
        COUNT(*) FILTER (
            WHERE reorder_level < 0
        ),
        COUNT(*) FILTER (
            WHERE stock_quantity <= reorder_level
        )
    FROM public.inventory;
""")

inventory_check = cur.fetchone()


print()
print("INVENTORY VALIDATION")
print("-" * 60)

print(f"Inventory records       : {inventory_check[0]}")
print(f"Negative stock records  : {inventory_check[1]}")
print(f"Negative reorder levels : {inventory_check[2]}")
print(f"Reorder required        : {inventory_check[3]}")


# ----------------------------------------------------------
# 6. DELIVERY VALIDATION
# ----------------------------------------------------------

cur.execute("""
    SELECT
        COUNT(*),
        COUNT(*) FILTER (
            WHERE delivery_status = 'Delayed'
        ),
        COALESCE(
            SUM(
                CASE
                    WHEN delivery_status = 'Delayed'
                    THEN 1
                    ELSE 0
                END
            ),
            0
        )
    FROM public.deliveries;
""")

delivery_check = cur.fetchone()


print()
print("DELIVERY VALIDATION")
print("-" * 60)

print(f"Total deliveries : {delivery_check[0]}")
print(f"Delayed          : {delivery_check[1]}")


# ----------------------------------------------------------
# 7. FINAL VALIDATION
# ----------------------------------------------------------

errors = []

if inventory_check[1] > 0:
    errors.append("Negative inventory detected.")

if inventory_check[2] > 0:
    errors.append("Negative reorder level detected.")

if new_kpis[0] != old_kpis[0] - excluded[0]:
    errors.append("Order count calculation mismatch.")

if new_kpis[1] != old_kpis[1] - excluded[1]:
    errors.append("Units sold calculation mismatch.")


print()
print("=" * 60)

if errors:

    print("VALIDATION STATUS: FAILED")

    for error in errors:
        print(" -", error)

else:

    print("VALIDATION STATUS: PASSED")
    print()
    print("NovaIQ business rules are internally consistent.")

print("=" * 60)


cur.close()
conn.close()