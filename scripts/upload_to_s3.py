
import boto3
import logging
import importlib.util
from pathlib import Path
from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")

# Load existing logging configuration
logging_path = PROJECT_DIR / "logs" / "logging_setup.py"

spec = importlib.util.spec_from_file_location(
    "logging_setup", logging_path
)
logging_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logging_module)

logger = logging.getLogger(__name__)

BUCKET_NAME = "retail-sale-data-pipeline-unique"
REGION = "ap-southeast-2"

# Local files and their S3 destinations
FILES_TO_UPLOAD = {
    "bronze": [
        (
            PROJECT_DIR / "data" / "raw" / "Online Retail.xlsx",
            "bronze/Online Retail.xlsx"
        )
    ],

    "silver": [
        (
            PROJECT_DIR / "data" / "processed" / "cleaned_retail_data.parquet",
            "silver/cleaned_retail_data.parquet"
        )
    ],

    "gold": [
        (
            PROJECT_DIR / "data" / "processed" / "invoice_revenue.csv",
            "gold/invoice_revenue.csv"
        ),
        (
            PROJECT_DIR / "data" / "processed" / "country_revenue.csv",
            "gold/country_revenue.csv"
        ),
        (
            PROJECT_DIR / "data" / "processed" / "product_revenue.csv",
            "gold/product_revenue.csv"
        ),
        (
            PROJECT_DIR / "data" / "processed" / "monthly_revenue.csv",
            "gold/monthly_revenue.csv"
        )
    ]
}

try:
    logger.info("Bronze, Silver and Gold upload started")

    # Validate all local files before uploading
    for layer, files in FILES_TO_UPLOAD.items():
        for local_file, s3_key in files:
            if not local_file.exists():
                raise FileNotFoundError(
                    f"File not found: {local_file}"
                )

    s3 = boto3.client("s3", region_name=REGION)

    # Upload each layer
    for layer, files in FILES_TO_UPLOAD.items():

        logger.info("Uploading %s layer", layer.upper())

        for local_file, s3_key in files:

            s3.upload_file(
                str(local_file),
                BUCKET_NAME,
                s3_key
            )

            logger.info(
                "Uploaded successfully: %s",
                s3_key
            )

    logger.info("All data lake layers uploaded successfully")

except Exception:
    logger.exception("Data lake upload failed")
    raise

