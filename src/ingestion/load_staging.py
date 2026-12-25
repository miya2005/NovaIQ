import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

PROCESSED_DIR = os.path.join("data", "processed")


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


TABLES = {
    "customers": "customer_id",
    "products": "product_id",
    "orders": "order_id",
    "inventory": "inventory_id",
    "suppliers": "supplier_id",
    "deliveries": "delivery_id"
}


def create_staging_table(cursor, table_name, df):

    columns = []

    for column in df.columns:
        columns.append(f'"{column}" TEXT')

    column_sql = ", ".join(columns)

    query = f"""
        CREATE TABLE IF NOT EXISTS staging_{table_name} (
            {column_sql}
        );
    """

    cursor.execute(query)


def load_table(cursor, table_name, df):

    staging_table = f"staging_{table_name}"

    cursor.execute(
        f'DELETE FROM "{staging_table}";'
    )

    columns = list(df.columns)

    column_sql = ", ".join(
        f'"{column}"' for column in columns
    )

    placeholders = ", ".join(
        ["%s"] * len(columns)
    )

    query = f"""
        INSERT INTO "{staging_table}"
        ({column_sql})
        VALUES ({placeholders});
    """

    for row in df.itertuples(index=False, name=None):

        values = [
            None if pd.isna(value) else str(value)
            for value in row
        ]

        cursor.execute(
            query,
            values
        )

    print(
        f"Loaded {table_name}: "
        f"{len(df)} rows -> {staging_table}"
    )


def main():

    print("=" * 60)
    print("NovaIQ STAGING DATA LOAD")
    print("=" * 60)

    connection = get_connection()
    cursor = connection.cursor()

    try:

        for table_name in TABLES:

            file_path = os.path.join(
                PROCESSED_DIR,
                f"{table_name}_clean.csv"
            )

            df = pd.read_csv(file_path)

            create_staging_table(
                cursor,
                table_name,
                df
            )

            load_table(
                cursor,
                table_name,
                df
            )

        connection.commit()

        print("=" * 60)
        print("STAGING LOAD COMPLETED SUCCESSFULLY")
        print("=" * 60)

    except Exception as error:

        connection.rollback()

        print("STAGING LOAD FAILED")
        print(error)

        raise

    finally:

        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()