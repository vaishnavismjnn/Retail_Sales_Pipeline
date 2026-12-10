import importlib.util
import logging
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

LOGGING_FILE = PROJECT_DIR / "logs" / "logging_setup.py"

spec = importlib.util.spec_from_file_location(
    "logging_setup", LOGGING_FILE
)

logging_setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logging_setup)

logger = logging_setup.get_logger(__name__)
import pandas as pd

# Project directory
PROJECT_DIR =  Path(r"D:\Retail_Sales_Pipeline").resolve().parent.parent

# Input and output paths
input_file =Path(r"D:\Retail_Sales_Pipeline\data\processed\cleaned_retail_data.csv")
output_dir = Path(r"D:\Retail_Sales_Pipeline\data\processed")

# Read cleaned dataset
df = pd.read_csv(input_file)

# Convert InvoiceDate into datetime
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

# 1. Calculate total sales revenue
sales_df = df[df["TransactionType"] == "Sale"].copy()

total_sales = sales_df["LineAmount"].sum()

print("\nTotal Sales Revenue:", round(total_sales, 2))

# 2. Calculate return value
returns_df = df[df["TransactionType"] == "Return"].copy()

total_returns = returns_df["LineAmount"].sum()

print("Total Return Value:", round(abs(total_returns), 2))

# 3. Invoice-wise revenue
invoice_revenue = (
    sales_df.groupby("InvoiceNo")["LineAmount"]
    .sum()
    .reset_index()
)

invoice_revenue.rename(
    columns={"LineAmount": "InvoiceRevenue"},
    inplace=True
)

print("\nInvoice-wise Revenue:")
print(invoice_revenue.head())

# 4. Country-wise revenue
country_revenue = (
    sales_df.groupby("Country")["LineAmount"]
    .sum()
    .reset_index()
    .sort_values(by="LineAmount", ascending=False)
)

print("\nTop 10 Countries by Revenue:")
print(country_revenue.head(10))

# 5. Product-wise revenue
product_revenue = (
    sales_df.groupby("StockCode")["LineAmount"]
    .sum()
    .reset_index()
    .sort_values(by="LineAmount", ascending=False)
)

print("\nTop 10 Products by Revenue:")
print(product_revenue.head(10))

# 6. Monthly revenue
sales_df["Month"] = sales_df["InvoiceDate"].dt.to_period("M").astype(str)

monthly_revenue = (
    sales_df.groupby("Month")["LineAmount"]
    .sum()
    .reset_index()
)

print("\nMonthly Revenue:")
print(monthly_revenue)

# 7. Save transformed outputs
invoice_revenue.to_csv(output_dir / "invoice_revenue.csv", index=False)
country_revenue.to_csv(output_dir / "country_revenue.csv", index=False)
product_revenue.to_csv(output_dir / "product_revenue.csv", index=False)
monthly_revenue.to_csv(output_dir / "monthly_revenue.csv", index=False)

print("\nAll transformation outputs saved successfully.")
logger.info("Data transformation started")

logger.info("Cleaned dataset loaded successfully")

logger.info("Sales and returns separated")

logger.info("Total sales revenue calculated")

logger.info("Invoice revenue aggregation completed")

logger.info("Country revenue aggregation completed")

logger.info("Product revenue aggregation completed")

logger.info("Monthly revenue aggregation completed")

logger.info("Transformation output files saved")

logger.info("Data transformation completed successfully")
