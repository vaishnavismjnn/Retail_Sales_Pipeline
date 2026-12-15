
import json
import time
import pandas as pd
from pathlib import Path
from kafka import KafkaProducer

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "processed" / "cleaned_retail_data.csv"

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)

topic = "retail-transactions"

try:
    df = pd.read_csv(DATA_FILE)

    print("Total records:", len(df))
    print("Streaming actual cleaned retail data...")

    for record in df.to_dict(orient="records"):

        # Convert missing values to JSON null
        record = {
            key: None if pd.isna(value) else value
            for key, value in record.items()
        }

        producer.send(topic, value=record)
        producer.flush()

        print("Sent:", record)
        time.sleep(1)

except KeyboardInterrupt:
    print("Producer stopped.")

finally:
    producer.close()
