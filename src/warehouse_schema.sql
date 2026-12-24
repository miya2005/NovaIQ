-- ============================================================
-- NovaIQ DATA WAREHOUSE SCHEMA
-- ============================================================

CREATE SCHEMA IF NOT EXISTS warehouse;

-- ============================================================
-- DIMENSION: CUSTOMERS
-- ============================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_customers (
    customer_key SERIAL PRIMARY KEY,
    customer_id INT NOT NULL UNIQUE,
    customer_name VARCHAR(150),
    email VARCHAR(150),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    created_at TIMESTAMP
);

-- ============================================================
-- DIMENSION: PRODUCTS
-- ============================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_products (
    product_key SERIAL PRIMARY KEY,
    product_id INT NOT NULL UNIQUE,
    product_name VARCHAR(150),
    category VARCHAR(100),
    unit_price NUMERIC(12,2),
    cost_price NUMERIC(12,2),
    created_at TIMESTAMP
);

-- ============================================================
-- DIMENSION: SUPPLIERS
-- ============================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_suppliers (
    supplier_key SERIAL PRIMARY KEY,
    supplier_id INT NOT NULL UNIQUE,
    supplier_name VARCHAR(150),
    contact_email VARCHAR(150),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    lead_time_days INT,
    rating NUMERIC(5,2),
    created_at TIMESTAMP
);

-- ============================================================
-- FACT: ORDERS
-- ============================================================

CREATE TABLE IF NOT EXISTS warehouse.fact_orders (
    order_key BIGSERIAL PRIMARY KEY,
    order_id INT NOT NULL,
    customer_key INT REFERENCES warehouse.dim_customers(customer_key),
    product_key INT REFERENCES warehouse.dim_products(product_key),
    order_date DATE,
    quantity INT,
    order_status VARCHAR(50),
    revenue NUMERIC(14,2),
    cost NUMERIC(14,2),
    profit NUMERIC(14,2),
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- FACT: INVENTORY
-- ============================================================

CREATE TABLE IF NOT EXISTS warehouse.fact_inventory (
    inventory_key BIGSERIAL PRIMARY KEY,
    product_key INT REFERENCES warehouse.dim_products(product_key),
    supplier_key INT REFERENCES warehouse.dim_suppliers(supplier_key),
    stock_quantity INT,
    reorder_level INT,
    inventory_date DATE,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- FACT: DELIVERIES
-- ============================================================

CREATE TABLE IF NOT EXISTS warehouse.fact_deliveries (
    delivery_key BIGSERIAL PRIMARY KEY,
    delivery_id INT NOT NULL,
    order_id INT,
    warehouse_name VARCHAR(150),
    courier_partner VARCHAR(150),
    dispatch_date DATE,
    expected_delivery_date DATE,
    actual_delivery_date DATE,
    delivery_status VARCHAR(50),
    delay_days INT,
    delivery_city VARCHAR(100),
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- INDEXES
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_fact_orders_customer
ON warehouse.fact_orders(customer_key);

CREATE INDEX IF NOT EXISTS idx_fact_orders_product
ON warehouse.fact_orders(product_key);

CREATE INDEX IF NOT EXISTS idx_fact_inventory_product
ON warehouse.fact_inventory(product_key);

CREATE INDEX IF NOT EXISTS idx_fact_inventory_supplier
ON warehouse.fact_inventory(supplier_key);

CREATE INDEX IF NOT EXISTS idx_fact_deliveries_order
ON warehouse.fact_deliveries(order_id);