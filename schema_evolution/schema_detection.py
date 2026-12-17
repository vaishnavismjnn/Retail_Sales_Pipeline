
import pandas as pd
import json
from pathlib import Path

# Dataset paths
BASE_DIR = Path(__file__).parent

V1_PATH = BASE_DIR / "test_data" / "retail_schema_v1.csv"
V2_PATH = BASE_DIR / "test_data" / "retail_schema_v2.csv"

SCHEMA_DIR = BASE_DIR / "schemas"
SCHEMA_DIR.mkdir(exist_ok=True)


def extract_schema(file_path):
    """Extract column names and data types from a CSV."""

    df = pd.read_csv(file_path)

    schema = {}

    for column in df.columns:
        schema[column] = str(df[column].dtype)

    return schema


def compare_schemas(old_schema, new_schema):

    old_columns = set(old_schema.keys())
    new_columns = set(new_schema.keys())

    added_columns = new_columns - old_columns
    removed_columns = old_columns - new_columns

    modified_columns = {}

    for column in old_columns.intersection(new_columns):
        if old_schema[column] != new_schema[column]:
            modified_columns[column] = {
                "old_type": old_schema[column],
                "new_type": new_schema[column]
            }

    return {
        "added_columns": sorted(added_columns),
        "removed_columns": sorted(removed_columns),
        "modified_columns": modified_columns
    }


if __name__ == "__main__":

    old_schema = extract_schema(V1_PATH)
    new_schema = extract_schema(V2_PATH)

    changes = compare_schemas(old_schema, new_schema)

    print("\n========== SCHEMA COMPARISON ==========")

    print("\nOriginal Schema Columns:", len(old_schema))
    print("Incoming Schema Columns:", len(new_schema))

    print("\nAdded Columns:")
    print(changes["added_columns"] or "None")

    print("\nRemoved Columns:")
    print(changes["removed_columns"] or "None")

    print("\nModified Columns:")
    print(changes["modified_columns"] or "None")

    # Save detected schema
    with open(SCHEMA_DIR / "schema_v2.json", "w") as file:
        json.dump(new_schema, file, indent=4)

    # Save comparison report
    with open(BASE_DIR / "reports" / "schema_comparison.json", "w") as file:
        json.dump(changes, file, indent=4)

    print("\nSchema comparison completed.")
    print("Updated schema saved successfully.")
