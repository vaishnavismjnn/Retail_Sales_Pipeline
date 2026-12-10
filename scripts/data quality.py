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
PROJECT_DIR = Path(r"D:\Retail_Sales_Pipeline").resolve().parent.parent

# Read cleaned dataset
file_path =Path(r"D:\Retail_Sales_Pipeline\data\processed\cleaned_retail_data.csv")

df = pd.read_csv(file_path)

print("DATA QUALITY REPORT")
print("-------------------")

# 1. Check missing invoice numbers
missing_invoice = df["InvoiceNo"].isna().sum()

# 2. Check missing product codes
missing_stock = df["StockCode"].isna().sum()

# 3. Check zero quantities
zero_quantity = (df["Quantity"] == 0).sum()

# 4. Check negative prices
negative_price = (df["UnitPrice"] < 0).sum()

# 5. Check duplicate records
duplicates = df.duplicated().sum()

# 6. Check missing dates
missing_dates = df["InvoiceDate"].isna().sum()

# 7. Check missing countries
missing_country = df["Country"].isna().sum()

# 8. Check missing customer IDs
missing_customer = df["CustomerID"].isna().sum()

# Display results
checks = {
    "Missing InvoiceNo": missing_invoice,
    "Missing StockCode": missing_stock,
    "Zero Quantity": zero_quantity,
    "Negative UnitPrice": negative_price,
    "Duplicate Records": duplicates,
    "Missing InvoiceDate": missing_dates,
    "Missing Country": missing_country,
    "Missing CustomerID": missing_customer
}

for check, count in checks.items():
    status = "PASS" if count == 0 else "REVIEW"
    print(f"{check}: {count} | {status}")

# Overall record count
print("\nTotal Records:", len(df))

# Check whether all line amounts match quantity * unit price
expected_amount = df["Quantity"] * df["UnitPrice"]

amount_mismatch = (
    (df["LineAmount"] - expected_amount).abs() > 0.000001
).sum()

print("LineAmount Mismatches:", amount_mismatch)

# Save quality report
report = pd.DataFrame(
    list(checks.items()),
    columns=["Check", "Issue_Count"]
)

report.loc[len(report)] = [
    "LineAmount Mismatches",
    amount_mismatch
]

report_file = Path(r"D:\Retail_Sales_Pipeline\output\data_quality_report.csv")

report_file.parent.mkdir(parents=True, exist_ok=True)
report.to_csv(report_file, index=False)

print("\nQuality report saved successfully.")
logger.info("Data quality checks started")

logger.info("Cleaned dataset loaded for validation")

logger.info("Missing value checks completed")

logger.info("Duplicate checks completed")

logger.info("LineAmount validation completed")

logger.info("Data quality report generated")

logger.info("Data quality checks completed successfully")
