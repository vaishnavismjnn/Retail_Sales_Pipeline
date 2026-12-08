from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = (
    f"postgresql+psycopg2://{os.getenv('DB_USER')}:"
    f"{os.getenv('DB_PASSWORD')}@"
    f"{os.getenv('DB_HOST')}:"
    f"{os.getenv('DB_PORT')}/"
    f"{os.getenv('DB_NAME')}"
)

engine = create_engine(DATABASE_URL)

create_table_query = """
CREATE TABLE IF NOT EXISTS retail_sales (
    id BIGSERIAL PRIMARY KEY,
    InvoiceNo VARCHAR(20),
    StockCode VARCHAR(30),
    Description TEXT,
    Quantity INTEGER,
    InvoiceDate TIMESTAMP,
    UnitPrice NUMERIC(12, 2),
    CustomerID BIGINT,
    Country VARCHAR(100),
    TransactionType VARCHAR(20),
    IsZeroPrice BOOLEAN,
    LineAmount NUMERIC(14, 2)
);
"""

try:
    with engine.begin() as connection:
        connection.execute(text(create_table_query))

    print("Retail sales table created successfully!")

except Exception as e:
    print("Error:", e)

finally:
    engine.dispose()