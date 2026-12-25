import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

RAW_DIR = os.path.join("data", "raw")


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def extract_table(table_name):
    connection = get_connection()

    try:
        query = f"SELECT * FROM public.{table_name}"
        df = pd.read_sql_query(query, connection)

        output_path = os.path.join(
            RAW_DIR,
            f"{table_name}.csv"
        )

        df.to_csv(output_path, index=False)

        print(
            f"Extracted {table_name}: "
            f"{len(df)} rows -> {output_path}"
        )

    finally:
        connection.close()


if __name__ == "__main__":

    os.makedirs(RAW_DIR, exist_ok=True)

    tables = [
        "customers",
        "products",
        "orders",
        "inventory",
        "suppliers",
        "deliveries"
    ]

    for table in tables:
        extract_table(table)

    print("\nNovaIQ PostgreSQL extraction completed successfully.")