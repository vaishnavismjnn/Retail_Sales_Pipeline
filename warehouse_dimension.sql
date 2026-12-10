
-- Create a separate warehouse schema
CREATE SCHEMA IF NOT EXISTS warehouse;

-- 1. Date dimension
CREATE TABLE IF NOT EXISTS warehouse.dim_date (
    date_key INTEGER PRIMARY KEY,
    date_value DATE UNIQUE,
    day INTEGER,
    month INTEGER,
    month_name VARCHAR(20),
    quarter INTEGER,
    year INTEGER
);

-- 2. Customer dimension
CREATE TABLE IF NOT EXISTS warehouse.dim_customer (
    customer_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT UNIQUE
);

-- 3. Product dimension
CREATE TABLE IF NOT EXISTS warehouse.dim_product (
    product_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    stock_code VARCHAR(50) UNIQUE,
    description TEXT
);

-- 4. Country dimension
CREATE TABLE IF NOT EXISTS warehouse.dim_country (
    country_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    country_name VARCHAR(100) UNIQUE
);

-- 5. Central sales fact table
CREATE TABLE IF NOT EXISTS warehouse.fact_sales (
    sales_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    source_row_id BIGINT UNIQUE,
    invoice_no VARCHAR(50),

    date_key INTEGER REFERENCES warehouse.dim_date(date_key),
    customer_key BIGINT REFERENCES warehouse.dim_customer(customer_key),
    product_key BIGINT REFERENCES warehouse.dim_product(product_key),
    country_key BIGINT REFERENCES warehouse.dim_country(country_key),

    quantity INTEGER,
    unit_price NUMERIC(12, 4),
    line_amount NUMERIC(14, 4),

    transaction_type VARCHAR(30),
    is_zero_price BOOLEAN
);


-- 1. Populate Date Dimension
INSERT INTO warehouse.dim_date (
    date_key,
    date_value,
    day,
    month,
    month_name,
    quarter,
    year
)
SELECT DISTINCT
    TO_CHAR(invoicedate::date, 'YYYYMMDD')::INTEGER,
    invoicedate::date,
    EXTRACT(DAY FROM invoicedate)::INTEGER,
    EXTRACT(MONTH FROM invoicedate)::INTEGER,
    TO_CHAR(invoicedate, 'Month'),
    EXTRACT(QUARTER FROM invoicedate)::INTEGER,
    EXTRACT(YEAR FROM invoicedate)::INTEGER
FROM retail_sales
WHERE invoicedate IS NOT NULL
ON CONFLICT (date_key) DO NOTHING;


-- 2. Populate Customer Dimension
INSERT INTO warehouse.dim_customer (customer_id)
SELECT DISTINCT customerid
FROM retail_sales
WHERE customerid IS NOT NULL
ON CONFLICT (customer_id) DO NOTHING;


-- 3. Populate Product Dimension
INSERT INTO warehouse.dim_product (
    stock_code,
    description
)
SELECT
    stockcode,
    MAX(description)
FROM retail_sales
WHERE stockcode IS NOT NULL
GROUP BY stockcode
ON CONFLICT (stock_code)
DO UPDATE SET description = EXCLUDED.description;


-- 4. Populate Country Dimension
INSERT INTO warehouse.dim_country (country_name)
SELECT DISTINCT country
FROM retail_sales
WHERE country IS NOT NULL
ON CONFLICT (country_name) DO NOTHING;


SELECT 'dim_date' AS table_name, COUNT(*) AS total_rows
FROM warehouse.dim_date

UNION ALL

SELECT 'dim_customer', COUNT(*)
FROM warehouse.dim_customer

UNION ALL

SELECT 'dim_product', COUNT(*)
FROM warehouse.dim_product

UNION ALL

SELECT 'dim_country', COUNT(*)
FROM warehouse.dim_country;

