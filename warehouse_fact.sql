
INSERT INTO warehouse.fact_sales (
    source_row_id,
    invoice_no,
    date_key,
    customer_key,
    product_key,
    country_key,
    quantity,
    unit_price,
    line_amount,
    transaction_type,
    is_zero_price
)
SELECT
    rs.id,
    rs.invoiceno,
    dd.date_key,
    dc.customer_key,
    dp.product_key,
    dco.country_key,
    rs.quantity,
    rs.unitprice,
    rs.lineamount,
    rs.transactiontype,
    rs.iszeroprice

FROM retail_sales rs

LEFT JOIN warehouse.dim_date dd
    ON rs.invoicedate::date = dd.date_value

LEFT JOIN warehouse.dim_customer dc
    ON rs.customerid = dc.customer_id

LEFT JOIN warehouse.dim_product dp
    ON rs.stockcode = dp.stock_code

LEFT JOIN warehouse.dim_country dco
    ON rs.country = dco.country_name

ON CONFLICT (source_row_id) DO NOTHING;


SELECT
    COUNT(*) AS total_fact_records,
    COUNT(DISTINCT source_row_id) AS unique_source_records,
    SUM(line_amount) AS total_revenue
FROM warehouse.fact_sales;

SELECT
    (SELECT COUNT(*) FROM retail_sales) AS source_records,
    (SELECT COUNT(*) FROM warehouse.fact_sales) AS warehouse_records;

	SELECT
    COUNT(*) AS total_records,
    COUNT(customer_key) AS matched_customers,
    COUNT(product_key) AS matched_products,
    COUNT(date_key) AS matched_dates,
    COUNT(country_key) AS matched_countries
FROM warehouse.fact_sales;