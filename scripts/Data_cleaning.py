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

# File paths
raw_file = r"D:\Retail_Sales_Pipeline\data\raw\Online Retail.xlsx"
processed_dir =Path( r"D:\Retail_Sales_Pipeline\data\processed")

# Create processed folder if it does not exist
processed_dir.mkdir(parents=True, exist_ok=True)

# Read raw dataset
df = pd.read_excel(raw_file)

print("Original dataset shape:", df.shape)

# 1. Remove exact duplicate records
df = df.drop_duplicates()

print("Shape after removing duplicates:", df.shape)

# 2. Handle missing product descriptions
df["Description"] = df["Description"].fillna("Unknown")

# 3. Convert CustomerID to nullable integer
df["CustomerID"] = pd.to_numeric(
    df["CustomerID"], errors="coerce"
).astype("Int64")

# 4. Separate records with negative unit prices
invalid_records = df[df["UnitPrice"] < 0].copy()

# Keep records with non-negative unit prices
df = df[df["UnitPrice"] >= 0].copy()

# 5. Identify transaction types
df["TransactionType"] = "Sale"

cancellation_mask = df["InvoiceNo"].astype(str).str.startswith("C")
return_mask = df["Quantity"] < 0

df.loc[return_mask, "TransactionType"] = "Return"
df.loc[cancellation_mask, "TransactionType"] = "Cancellation"

# 6. Identify zero-price records
df["IsZeroPrice"] = df["UnitPrice"] == 0

# 7. Calculate line amount
df["LineAmount"] = df["Quantity"] * df["UnitPrice"]

# 8. Save cleaned dataset
cleaned_file = processed_dir / "cleaned_retail_data.csv"
df.to_csv(cleaned_file, index=False)

# 9. Save invalid records separately
invalid_file = processed_dir / "invalid_records.csv"
invalid_records.to_csv(invalid_file, index=False)

# 10. Display cleaning summary
print("\nData Cleaning Summary")
print("---------------------")

print("Final cleaned records:", len(df))
print("Invalid records:", len(invalid_records))
print("Missing descriptions:", (df["Description"] == "Unknown").sum())
print("Missing CustomerIDs:", df["CustomerID"].isna().sum())
print("Return records:", (df["TransactionType"] == "Return").sum())
print("Cancellation records:", (df["TransactionType"] == "Cancellation").sum())
print("Zero-price records:", df["IsZeroPrice"].sum())

print("\nTransaction Type Distribution:")
print(df["TransactionType"].value_counts())

print("\nCleaned dataset saved at:", cleaned_file)
print("Invalid records saved at:", invalid_file)

logger.info("Data cleaning started")

# After reading dataset
logger.info("Dataset loaded. Rows: %s", len(df))

# After removing duplicates
logger.info("Duplicates removed. Rows remaining: %s", len(df))

# After handling missing descriptions
logger.info("Missing descriptions handled")

# After CustomerID conversion
logger.info("CustomerID conversion completed")

# After identifying invalid records
logger.info("Invalid records identified: %s", len(invalid_records))

# After calculating LineAmount
logger.info("LineAmount calculation completed")

# After saving CSV files
logger.info("Cleaned dataset and invalid records saved")

logger.info("Data cleaning completed successfully")
