import time
import pandas as pd
from pathlib import Path
import importlib.util

PROJECT_DIR = Path(__file__).resolve().parent.parent

# Logging setup
LOGGING_FILE = PROJECT_DIR / "logs" / "logging_setup.py"

spec = importlib.util.spec_from_file_location(
    "logging_setup", LOGGING_FILE
)
logging_setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logging_setup)

logger = logging_setup.get_logger(__name__)

# File paths
CSV_FILE = PROJECT_DIR / "data" / "processed" / "cleaned_retail_data.csv"
PARQUET_FILE = PROJECT_DIR / "data" / "processed" / "cleaned_retail_data.parquet"

try:
    logger.info("Parquet processing started")

    # Read cleaned CSV
    df = pd.read_csv(CSV_FILE)
    logger.info("Cleaned CSV loaded: %s", df.shape)

    # Convert CSV to Parquet
    df.to_parquet(PARQUET_FILE, index=False, engine="pyarrow")

    # Read Parquet file
    parquet_df = pd.read_parquet(PARQUET_FILE, engine="pyarrow")

    # Validate records
    logger.info("Parquet file read successfully")
    logger.info("Parquet shape: %s", parquet_df.shape)

    # Compare CSV and Parquet
    logger.info("CSV row count: %s", len(df))
    logger.info("Parquet row count: %s", len(parquet_df))

    logger.info("Column names match: %s",
                list(df.columns) == list(parquet_df.columns))

    logger.info("Missing values in Parquet:\n%s",
                parquet_df.isnull().sum())

    logger.info("Parquet file created successfully")
    logger.info("Parquet dataset shape: %s", df.shape)
    # Compare file sizes
    csv_size = CSV_FILE.stat().st_size / (1024 * 1024)
    parquet_size = PARQUET_FILE.stat().st_size / (1024 * 1024)

    logger.info("CSV file size: %.2f MB", csv_size)
    logger.info("Parquet file size: %.2f MB", parquet_size)

    # Calculate storage reduction
    reduction = ((csv_size - parquet_size) / csv_size) * 100

    logger.info("Storage reduction: %.2f%%", reduction)
    start_time = time.perf_counter()
    csv_df = pd.read_csv(CSV_FILE)
    csv_read_time = time.perf_counter() - start_time

    start_time = time.perf_counter()
    parquet_df = pd.read_parquet(PARQUET_FILE)
    parquet_read_time = time.perf_counter() - start_time

    logger.info("CSV read time: %.4f seconds", csv_read_time)
    logger.info("Parquet read time: %.4f seconds", parquet_read_time)

# Compare read performance
    if parquet_read_time < csv_read_time:
        logger.info("Parquet was faster to read")
    else:
        logger.info("CSV was faster to read")
except Exception:
    logger.exception("Parquet processing failed")
    raise
