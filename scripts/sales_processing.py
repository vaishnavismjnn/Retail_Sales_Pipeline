
import csv
from pathlib import Path
# Define the CSV file path
PROJECT_DIR = Path(r"D:\Retail_Sales_Pipeline").resolve().parent.parent
file_path = r"D:\Retail_Sales_Pipeline\data\orders.csv"
def calculate_order_amount(quantity, price):
    return quantity * price


def classify_order(total_amount):
    if total_amount > 50000:
        return "High Value"
    elif total_amount >= 10000:
        return "Medium Value"
    else:
        return "Low Value"


def process_orders():

    total_revenue = 0
    valid_orders = 0
    invalid_orders = 0

    order_categories = {
        "High Value": 0,
        "Medium Value": 0,
        "Low Value": 0
    }

    try:
        with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

            reader = csv.DictReader(file)

            required_columns = {
                "order_id", "product", "quantity", "price"
            }

            if not required_columns.issubset(reader.fieldnames or []):
                print("Error: Required CSV columns are missing.")
                return None

            for row in reader:

                order_id = row.get("order_id") or "UNKNOWN"

                try:
                    product = row["product"]
                    quantity = int(row["quantity"])
                    price = float(row["price"])

                except (ValueError, TypeError, KeyError) as error:

                    print(f"Skipping order {order_id}: {error}")
                    invalid_orders += 1
                    continue

                else:

                    if quantity <= 0 or price <= 0:
                        print(f"Skipping order {order_id}: Invalid values")
                        invalid_orders += 1
                        continue

                    total_amount = calculate_order_amount(
                        quantity, price
                    )

                    category = classify_order(total_amount)

                    total_revenue += total_amount
                    valid_orders += 1
                    order_categories[category] += 1

                    print("Order ID:", order_id)
                    print("Product:", product)
                    print("Total Amount:", total_amount)
                    print("Category:", category)
                    print("-------------------------")

    except FileNotFoundError:
        print("Error: Orders CSV file not found.")
        return None

    print("\n========== SALES SUMMARY ==========")
    print("Valid Orders:", valid_orders)
    print("Invalid Orders:", invalid_orders)
    print("Total Revenue:", total_revenue)

    for category, count in order_categories.items():
        print(category, "Orders:", count)

    return total_revenue


process_orders()
