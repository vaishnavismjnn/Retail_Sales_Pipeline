/*DROP TABLE IF EXISTS retail_sales;

CREATE TABLE retail_sales (
    id BIGSERIAL PRIMARY KEY,
    invoiceno VARCHAR(20),
    stockcode VARCHAR(30),
    description TEXT,
    quantity INTEGER,
    invoicedate TIMESTAMP,
    unitprice NUMERIC(12, 2),
    customerid BIGINT,
    country VARCHAR(100),
    transactiontype VARCHAR(20),
    iszeroprice BOOLEAN,
    lineamount NUMERIC(14, 2)
);*/

SELECT COUNT(*) 
FROM retail_sales;

select * from retail_sales limit 10;

select transactiontype from retail_sales group by transactiontype;

SELECT SUM(lineamount)
FROM retail_sales
WHERE transactiontype = 'Sale';

SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'retail_sales';

SELECT COUNT(DISTINCT customerid) AS unique_customers
FROM retail_sales;

SELECT COUNT(DISTINCT stockcode) AS unique_products
FROM retail_sales;

--Total sales revenue
SELECT
    country,
    SUM(lineamount) AS total_revenue
FROM retail_sales
WHERE transactiontype = 'Sale'
GROUP BY country
ORDER BY total_revenue DESC;

--Average product selling price
SELECT
    ROUND(AVG(unitprice), 2) AS average_unit_price
FROM retail_sales
WHERE transactiontype = 'Sale';

--Average invoice value
SELECT
    ROUND(AVG(invoice_total), 2) AS average_invoice_value
FROM (
    SELECT
        invoiceno,
        SUM(lineamount) AS invoice_total
    FROM retail_sales
    WHERE transactiontype = 'Sale'
    GROUP BY invoiceno
) AS invoice_summary;

--Top 10 products by revenue
SELECT
    stockcode,
    MAX(description) AS product_name,
    SUM(lineamount) AS total_revenue
FROM retail_sales
WHERE transactiontype = 'Sale'
GROUP BY stockcode
ORDER BY total_revenue DESC
LIMIT 10;

--Top 10 products by quantity sold
SELECT
    stockcode,
    MAX(description) AS product_name,
    SUM(quantity) AS total_quantity_sold
FROM retail_sales
WHERE transactiontype = 'Sale'
GROUP BY stockcode
ORDER BY total_quantity_sold DESC
LIMIT 10;

--Product-wise average selling price
SELECT
    stockcode,
    MAX(description) AS product_name,
    ROUND(AVG(unitprice), 2) AS average_price,
    SUM(quantity) AS total_quantity_sold
FROM retail_sales
WHERE transactiontype = 'Sale'
GROUP BY stockcode
ORDER BY average_price DESC
LIMIT 10;

--Top 10 customers by spending
SELECT *
FROM (
    SELECT
        customerid,
        SUM(lineamount) AS total_spending,
        RANK() OVER (
            ORDER BY SUM(lineamount) DESC
        ) AS customer_rank
    FROM retail_sales
    WHERE transactiontype = 'Sale'
    AND customerid IS NOT NULL
    GROUP BY customerid
) AS ranked_customers
WHERE customer_rank <= 10;

--Repeat customers
SELECT
    customerid,
    COUNT(DISTINCT invoiceno) AS total_orders
FROM retail_sales
WHERE transactiontype = 'Sale'
AND customerid IS NOT NULL
GROUP BY customerid
HAVING COUNT(DISTINCT invoiceno) > 1
ORDER BY total_orders DESC;

--Average spending per customer
SELECT
    ROUND(AVG(customer_spending), 2) AS average_customer_spending
FROM (
    SELECT
        customerid,
        SUM(lineamount) AS customer_spending
    FROM retail_sales
    WHERE transactiontype = 'Sale'
    AND customerid IS NOT NULL
    GROUP BY customerid
) AS customer_summary;