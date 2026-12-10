
import importlib.util
import os

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

LOGGING_FILE = PROJECT_DIR / "logs" / "logging_setup.py"


# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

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

    return create_engine(database_url)


# --------------------------------------------------
# 5. REFRESH WAREHOUSE DIMENSIONS
# --------------------------------------------------

def load_dimensions(connection):

    logger.info("Refreshing warehouse dimension tables")

    # Clear fact and dimension tables together.
    # This handles the foreign key constraints.

    connection.execute(text("""
        TRUNCATE TABLE
            warehouse.fact_sales,
            warehouse.dim_customer,
            warehouse.dim_product,
            warehouse.dim_country,
            warehouse.dim_date
        RESTART IDENTITY
    """))

    # Date dimension

    connection.execute(text("""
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
            TRIM(TO_CHAR(invoicedate, 'Month')),
            EXTRACT(QUARTER FROM invoicedate)::INTEGER,
            EXTRACT(YEAR FROM invoicedate)::INTEGER
        FROM retail_sales
        WHERE invoicedate IS NOT NULL
    """))

    # Customer dimension

    connection.execute(text("""
        INSERT INTO warehouse.dim_customer (customer_id)
        SELECT DISTINCT customerid
        FROM retail_sales
        WHERE customerid IS NOT NULL
    """))

    # Product dimension

    connection.execute(text("""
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
    """))

    # Country dimension

    connection.execute(text("""
        INSERT INTO warehouse.dim_country (country_name)
        SELECT DISTINCT country
        FROM retail_sales
        WHERE country IS NOT NULL
    """))

    logger.info("All dimension tables refreshed successfully")


# --------------------------------------------------
# 6. LOAD FACT TABLE
# --------------------------------------------------

def load_fact_table(connection):

    logger.info("Loading warehouse fact table")

    connection.execute(text("""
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
    """))

    logger.info("Fact table loaded successfully")


# --------------------------------------------------
# 7. VALIDATE WAREHOUSE
# --------------------------------------------------

def validate_warehouse(connection):

    result = connection.execute(text("""
        SELECT
            (SELECT COUNT(*) FROM retail_sales)
                AS source_records,

            (SELECT COUNT(*) FROM warehouse.fact_sales)
                AS fact_records
    """)).mappings().one()

    source_records = result["source_records"]
    fact_records = result["fact_records"]

    logger.info("Source records: %s", source_records)
    logger.info("Fact records: %s", fact_records)

    if source_records != fact_records:

        raise ValueError(
            "Warehouse validation failed. "
            f"Source: {source_records}, "
            f"Fact: {fact_records}"
        )

    logger.info("Warehouse validation successful")


# --------------------------------------------------
# 8. EXECUTE WAREHOUSE REFRESH
# --------------------------------------------------

def load_warehouse():

    engine = None

    try:

        logger.info("Warehouse loading started")

        engine = get_database_engine()

        with engine.begin() as connection:

            connection.execute(text("SELECT 1"))

            logger.info("PostgreSQL connection successful")

            # Refresh dimension tables
            load_dimensions(connection)

            # Load fact table
            load_fact_table(connection)

            # Validate record counts
            validate_warehouse(connection)

        logger.info(
            "Warehouse loading completed successfully"
        )

    except Exception:

        logger.exception("Warehouse loading failed")
        raise

    finally:

        if engine is not None:
            engine.dispose()


# --------------------------------------------------
# 9. EXECUTE SCRIPT
# --------------------------------------------------

if __name__ == "__main__":
    load_warehouse()
