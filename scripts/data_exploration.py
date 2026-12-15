import pandas as pd
import importlib.util
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

LOGGING_FILE = PROJECT_DIR / "logs" / "logging_setup.py"

spec = importlib.util.spec_from_file_location(
    "logging_setup",
    LOGGING_FILE
)

logging_setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logging_setup)

logger = logging_setup.get_logger(__name__)





# Raw dataset path
# Raw dataset path
file_path = PROJECT_DIR / "data" / "raw" / "Online Retail.xlsx"

# Read Excel file
df = pd.read_excel(file_path)

# 1. Display first 5 records
print("\nFirst 5 Records:")
print(df.head())

# 2. Dataset dimensions
print("\nDataset Shape:")
print(df.shape)

# 3. Column names
print("\nColumn Names:")
print(df.columns.tolist())

# 4. Dataset information
print("\nDataset Information:")
df.info()

# 5. Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 6. Duplicate records
print("\nDuplicate Records:")
print(df.duplicated().sum())

# 7. Unique values in each column
print("\nUnique Values:")
print(df.nunique())

# 8. Negative quantity records
print("\nNegative Quantity Records:")
print((df["Quantity"] < 0).sum())

# 9. Zero price records
print("\nZero Price Records:")
print((df["UnitPrice"] == 0).sum())

# 10. Negative price records
print("\nNegative Price Records:")
print((df["UnitPrice"] < 0).sum())

# 11. Cancellation invoices
print("\nCancellation Invoices:")
print(df["InvoiceNo"].astype(str).str.startswith("C").sum())

logger.info("Data exploration started")

df = pd.read_excel(file_path)

logger.info("Dataset loaded successfully")
logger.info("Dataset shape: %s", df.shape)

logger.info("Checking missing values")
logger.info("\n%s", df.isnull().sum())

logger.info("Checking duplicate records")
logger.info("Duplicate count: %s", df.duplicated().sum())

logger.info("Data exploration completed successfully")
