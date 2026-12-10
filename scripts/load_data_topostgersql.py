
import pandas as pd
import importlib.util

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
import os


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "cleaned_retail_data.csv"
)


# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

LOGGING_FILE = PROJECT_DIR / "logs" / "logging_setup.py"

spec = importlib.util.spec_from_file_location(
    "logging_setup",
    LOGGING_FILE
)

logging_setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logging_setup)

logger = logging_setup.get_logger(__name__)


# --------------------------------------------------
# 3. LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

load_dotenv(PROJECT_DIR / ".env")

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")


# --------------------------------------------------
# 4. DATABASE CONNECTION
# --------------------------------------------------

def get_database_engine():

    required_values = {
        "DB_USER": DB_USER,
        "DB_PASSWORD": DB_PASSWORD,
        "DB_HOST": DB_HOST,
        "DB_PORT": DB_PORT,
        "DB_NAME": DB_NAME
    }

    missing_values = [
        key for key, value in required_values.items()
        if not value
    ]

    if missing_values:
        raise ValueError(
            f"Missing database settings: {missing_values}"
        )

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=int(DB_PORT),
        database=DB_NAME
    )

    engine = create_engine(database_url)

    return engine


# --------------------------------------------------
# 5. LOAD AND PREPARE DATA
# --------------------------------------------------

def prepare_data():

    logger.info("Reading cleaned retail dataset")

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    logger.info(
        "Dataset loaded successfully. Rows: %s",
        len(df)
    )

    # Convert column names to lowercase
    df.columns = df.columns.str.lower()

    # Convert InvoiceDate to datetime
    df["invoicedate"] = pd.to_datetime(
        df["invoicedate"]
    )

    # Convert CustomerID to nullable integer
    df["customerid"] = pd.to_numeric(
        df["customerid"],
        errors="coerce"
    ).astype("Int64")

    # Convert IsZeroPrice to boolean
    df["iszeroprice"] = df["iszeroprice"].astype(bool)

    logger.info("Dataset preparation completed")

    return df


# --------------------------------------------------
# 6. LOAD DATA INTO POSTGRESQL
# --------------------------------------------------

def load_data():

    engine = None

    try:

        logger.info("PostgreSQL data loading started")

        # Prepare dataset
        df = prepare_data()

        if df.empty:
            raise ValueError(
                "Cleaned dataset is empty. Loading stopped."
            )

        # Create database engine
        engine = get_database_engine()

        logger.info("Connecting to PostgreSQL")

        # Full refresh inside one transaction
        with engine.begin() as connection:

            # Verify database connection
            connection.execute(text("SELECT 1"))

            logger.info("PostgreSQL connection successful")

            # Clear previous records
            logger.info("Clearing existing retail_sales records")

            connection.execute(
                text(
                    "TRUNCATE TABLE retail_sales RESTART IDENTITY"
                )
            )

            # Load fresh records
            logger.info("Loading records into retail_sales")

            df.to_sql(
                name="retail_sales",
                con=connection,
                if_exists="append",
                index=False,
                chunksize=1000
            )

            logger.info(
                "Successfully loaded %s records",
                len(df)
            )

        logger.info("PostgreSQL data loading completed successfully")

    except Exception:

        logger.exception("PostgreSQL data loading failed")
        raise

    finally:

        if engine is not None:
            engine.dispose()


# --------------------------------------------------
# 7. EXECUTE SCRIPT
# --------------------------------------------------

if __name__ == "__main__":
    load_data()
