import os
from flask import Flask, jsonify
import psycopg2
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def rows_to_dict(cursor):
    columns = [desc[0] for desc in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


@app.route("/api/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "NovaIQ Analytics API"
    })


@app.route("/api/summary")
def summary():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
            SELECT
                COUNT(*) AS orders,
                COALESCE(SUM(quantity), 0) AS units,
                COALESCE(SUM(revenue), 0) AS revenue,
                COALESCE(SUM(cost), 0) AS cost,
                COALESCE(SUM(profit), 0) AS profit
            FROM analytics.order_performance
        """)

        row = cur.fetchone()

        return jsonify({
            "orders": row[0],
            "units": row[1],
            "revenue": float(row[2]),
            "cost": float(row[3]),
            "profit": float(row[4])
        })

    finally:
        conn.close()
@app.route("/api/orders")
def orders():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
            SELECT
                *
            FROM analytics.order_performance
            ORDER BY order_date, order_id
        """)

        return jsonify(rows_to_dict(cur))

    finally:
        conn.close()

@app.route("/api/products")
def products():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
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

        return jsonify(rows_to_dict(cur))

    finally:
        conn.close()


@app.route("/api/inventory")
def inventory():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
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

        return jsonify(rows_to_dict(cur))

    finally:
        conn.close()


@app.route("/api/deliveries")
def deliveries():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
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

        return jsonify(rows_to_dict(cur))

    finally:
        conn.close()


@app.route("/api/customers")
def customers():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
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

        return jsonify(rows_to_dict(cur))

    finally:
        conn.close()


@app.route("/api/daily-sales")
def daily_sales():
    conn = get_connection()

    try:
        cur = conn.cursor()

        cur.execute("""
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

        return jsonify(rows_to_dict(cur))

    finally:
        conn.close()


if __name__ == "__main__":
    print("=" * 60)
    print("NovaIQ ANALYTICS API")
    print("=" * 60)
    print("API running at http://127.0.0.1:5001")
    print("=" * 60)

    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False
    )