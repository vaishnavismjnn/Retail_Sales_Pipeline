
import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from pathlib import Path

# Project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(PROJECT_DIR / ".env")

# Database connection
DATABASE_URL = (
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:"
    f"{os.getenv('DB_PASSWORD')}@"
    f"{os.getenv('DB_HOST')}:"
    f"{os.getenv('DB_PORT')}/"
    f"{os.getenv('DB_NAME')}"
)

engine = create_engine(DATABASE_URL)

# Read cleaned CSV
file_path = PROJECT_DIR / "data" / "processed" / "cleaned_retail_data.csv"

df = pd.read_csv(file_path)

# Convert columns to appropriate data types
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["CustomerID"] = df["CustomerID"].astype("Int64")
df["IsZeroPrice"] = df["IsZeroPrice"].astype(bool)
df.columns = df.columns.str.lower()
try:
    # Load data into PostgreSQL
    df.to_sql(
    name="retail_sales",
    con=engine,
    if_exists="append",
    index=False,
    chunksize=1000
    )

    print("Data loaded successfully!")
    print("Total rows loaded:", len(df))

except Exception as e:
    print("Data loading failed!")
    print(type(e).__name__)
    print(str(e))

finally:
    engine.dispose()
