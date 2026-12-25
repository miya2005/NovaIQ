import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


# ============================================================
# LOAD DIMENSIONS
# ============================================================

def load_dimensions(conn):

    cur = conn.cursor()

    customers = pd.read_csv(
        os.path.join(PROCESSED_DIR, "customers_clean.csv")
    )

    products = pd.read_csv(
        os.path.join(PROCESSED_DIR, "products_clean.csv")
    )

    suppliers = pd.read_csv(
        os.path.join(PROCESSED_DIR, "suppliers_clean.csv")
    )

    # --------------------------------------------------------
    # CUSTOMERS
    # --------------------------------------------------------

    for _, row in customers.iterrows():

        cur.execute(
            """
            INSERT INTO warehouse.dim_customers
            (
                customer_id,
                customer_name,
                email,
                city,
                state,
                country,
                created_at
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s)

            ON CONFLICT (customer_id)
            DO UPDATE SET
                customer_name = EXCLUDED.customer_name,
                email = EXCLUDED.email,
                city = EXCLUDED.city,
                state = EXCLUDED.state,
                country = EXCLUDED.country,
                created_at = EXCLUDED.created_at
            """,
            (
                int(row["customer_id"]),
                row["customer_name"],
                row["email"],
                row["city"],
                row["state"],
                row["country"],
                row["created_at"]
            )
        )

    # --------------------------------------------------------
    # PRODUCTS
    # --------------------------------------------------------

    for _, row in products.iterrows():

        cur.execute(
            """
            INSERT INTO warehouse.dim_products
            (
                product_id,
                product_name,
                category,
                unit_price,
                cost_price,
                created_at
            )
            VALUES (%s,%s,%s,%s,%s,%s)

            ON CONFLICT (product_id)
            DO UPDATE SET
                product_name = EXCLUDED.product_name,
                category = EXCLUDED.category,
                unit_price = EXCLUDED.unit_price,
                cost_price = EXCLUDED.cost_price,
                created_at = EXCLUDED.created_at
            """,
            (
                int(row["product_id"]),
                row["product_name"],
                row["category"],
                float(row["unit_price"]),
                float(row["cost_price"]),
                row["created_at"]
            )
        )

    # --------------------------------------------------------
    # SUPPLIERS
    # --------------------------------------------------------

    for _, row in suppliers.iterrows():

        lead_time = (
            int(row["lead_time_days"])
            if pd.notna(row["lead_time_days"])
            else None
        )

        rating = (
            float(row["rating"])
            if pd.notna(row["rating"])
            else None
        )

        cur.execute(
            """
            INSERT INTO warehouse.dim_suppliers
            (
                supplier_id,
                supplier_name,
                contact_email,
                city,
                state,
                country,
                lead_time_days,
                rating,
                created_at
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)

            ON CONFLICT (supplier_id)
            DO UPDATE SET
                supplier_name = EXCLUDED.supplier_name,
                contact_email = EXCLUDED.contact_email,
                city = EXCLUDED.city,
                state = EXCLUDED.state,
                country = EXCLUDED.country,
                lead_time_days = EXCLUDED.lead_time_days,
                rating = EXCLUDED.rating,
                created_at = EXCLUDED.created_at
            """,
            (
                int(row["supplier_id"]),
                row["supplier_name"],
                row["contact_email"],
                row["city"],
                row["state"],
                row["country"],
                lead_time,
                rating,
                row["created_at"]
            )
        )

    conn.commit()
    cur.close()

    print(f"Loaded dim_customers: {len(customers)}")
    print(f"Loaded dim_products: {len(products)}")
    print(f"Loaded dim_suppliers: {len(suppliers)}")


# ============================================================
# LOAD FACT TABLES
# ============================================================

def load_facts(conn):

    cur = conn.cursor()

    # --------------------------------------------------------
    # READ PROCESSED DATA
    # --------------------------------------------------------

    customers = pd.read_csv(
        os.path.join(PROCESSED_DIR, "customers_clean.csv")
    )

    products = pd.read_csv(
        os.path.join(PROCESSED_DIR, "products_clean.csv")
    )

    orders = pd.read_csv(
        os.path.join(PROCESSED_DIR, "orders_clean.csv")
    )

    inventory = pd.read_csv(
        os.path.join(PROCESSED_DIR, "inventory_clean.csv")
    )

    deliveries = pd.read_csv(
        os.path.join(PROCESSED_DIR, "deliveries_clean.csv")
    )

    # --------------------------------------------------------
    # DIMENSION LOOKUPS
    # --------------------------------------------------------

    cur.execute(
        """
        SELECT customer_id, customer_key
        FROM warehouse.dim_customers
        """
    )

    customer_map = dict(cur.fetchall())

    cur.execute(
        """
        SELECT product_id, product_key
        FROM warehouse.dim_products
        """
    )

    product_map = dict(cur.fetchall())

    cur.execute(
        """
        SELECT supplier_id, supplier_key
        FROM warehouse.dim_suppliers
        """
    )

    supplier_map = dict(cur.fetchall())

    # --------------------------------------------------------
    # PRODUCT LOOKUPS
    #
    # Orders do not contain cost_price.
    # Inventory does not contain supplier_id.
    #
    # Both values are obtained through products.
    # --------------------------------------------------------

    product_cost_map = dict(
        zip(
            products["product_id"],
            products["cost_price"]
        )
    )

    product_supplier_map = dict(
        zip(
            products["product_id"],
            products["supplier_id"]
        )
    )

    # --------------------------------------------------------
    # CLEAR OLD FACT DATA
    # --------------------------------------------------------

    cur.execute(
        """
        DELETE FROM warehouse.fact_orders
        """
    )

    cur.execute(
        """
        DELETE FROM warehouse.fact_inventory
        """
    )

    cur.execute(
        """
        DELETE FROM warehouse.fact_deliveries
        """
    )

    # --------------------------------------------------------
    # FACT ORDERS
    # --------------------------------------------------------

    for _, row in orders.iterrows():

        order_id = int(row["order_id"])
        customer_id = int(row["customer_id"])
        product_id = int(row["product_id"])

        customer_key = customer_map.get(customer_id)
        product_key = product_map.get(product_id)

        quantity = int(row["quantity"])
        unit_price = float(row["unit_price"])

        # Get cost from PRODUCTS table
        cost_price = float(
            product_cost_map[product_id]
        )

        revenue = quantity * unit_price
        cost = quantity * cost_price
        profit = revenue - cost

        cur.execute(
            """
            INSERT INTO warehouse.fact_orders
            (
                order_id,
                customer_key,
                product_key,
                order_date,
                quantity,
                order_status,
                revenue,
                cost,
                profit
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                order_id,
                customer_key,
                product_key,
                row["order_date"],
                quantity,
                row["order_status"],
                revenue,
                cost,
                profit
            )
        )

    # --------------------------------------------------------
    # FACT INVENTORY
    # --------------------------------------------------------

    for _, row in inventory.iterrows():

        product_id = int(row["product_id"])

        product_key = product_map.get(product_id)

        # Inventory has no supplier_id.
        # Supplier comes from products.supplier_id.
        supplier_id = product_supplier_map.get(product_id)

        supplier_key = supplier_map.get(supplier_id)

        inventory_date = (
            row["last_restock_date"]
            if pd.notna(row["last_restock_date"])
            else row["updated_at"]
        )

        cur.execute(
            """
            INSERT INTO warehouse.fact_inventory
            (
                product_key,
                supplier_key,
                stock_quantity,
                reorder_level,
                inventory_date
            )
            VALUES (%s,%s,%s,%s,%s)
            """,
            (
                product_key,
                supplier_key,
                int(row["stock_quantity"]),
                int(row["reorder_level"]),
                inventory_date
            )
        )

    # --------------------------------------------------------
    # FACT DELIVERIES
    # --------------------------------------------------------

    for _, row in deliveries.iterrows():

        actual_delivery_date = (
            row["actual_delivery_date"]
            if pd.notna(row["actual_delivery_date"])
            else None
        )

        cur.execute(
            """
            INSERT INTO warehouse.fact_deliveries
            (
                delivery_id,
                order_id,
                warehouse_name,
                courier_partner,
                dispatch_date,
                expected_delivery_date,
                actual_delivery_date,
                delivery_status,
                delay_days,
                delivery_city
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                int(row["delivery_id"]),
                int(row["order_id"]),
                row["warehouse_name"],
                row["courier_partner"],
                row["dispatch_date"],
                row["expected_delivery_date"],
                actual_delivery_date,
                row["delivery_status"],
                int(row["delay_days"]),
                row["delivery_city"]
            )
        )

    conn.commit()
    cur.close()

    print(f"Loaded fact_orders: {len(orders)}")
    print(f"Loaded fact_inventory: {len(inventory)}")
    print(f"Loaded fact_deliveries: {len(deliveries)}")


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("NovaIQ DATA WAREHOUSE LOAD")
    print("=" * 60)

    conn = get_connection()

    try:

        load_dimensions(conn)
        load_facts(conn)

        print("=" * 60)
        print("WAREHOUSE LOAD COMPLETED SUCCESSFULLY")
        print("=" * 60)

    except Exception as error:

        conn.rollback()

        print("WAREHOUSE LOAD FAILED")
        print(error)

        raise

    finally:

        conn.close()


if __name__ == "__main__":
    main()