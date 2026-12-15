import json
from kafka import KafkaConsumer

consumer = KafkaConsumer(
    "retail-transactions",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="retail-sales-consumer",
    value_deserializer=lambda value: json.loads(value.decode("utf-8"))
)

def validate_transaction(transaction):

    required_fields = [
        "invoice_no",
        "stock_code",
        "quantity",
        "unit_price",
        "line_amount",
        "country",
        "event_time"
    ]

    for field in required_fields:
        if field not in transaction:
            return False, f"Missing field: {field}"

    if not transaction["invoice_no"]:
        return False, "Invalid invoice number"

    if transaction["quantity"] <= 0:
        return False, "Invalid quantity"

    if transaction["unit_price"] <= 0:
        return False, "Invalid unit price"

    expected_amount = round(
        transaction["quantity"] * transaction["unit_price"], 2
    )

    if transaction["line_amount"] != expected_amount:
        return False, "Incorrect line amount"

    return True, "Valid transaction"


print("Listening for retail transactions...")

try:
    for message in consumer:
        transaction = message.value

        is_valid, result = validate_transaction(transaction)

        if is_valid:
            print("VALID:", transaction)
        else:
            print("INVALID:", result, transaction)

except KeyboardInterrupt:
    print("Consumer stopped.")

finally:
    consumer.close()
