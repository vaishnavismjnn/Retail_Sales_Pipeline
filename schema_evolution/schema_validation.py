
import pandas as pd
import json
from pathlib import Path

BASE_DIR = Path(__file__).parent

DATA_PATH = BASE_DIR / "test_data" / "retail_schema_invalid.csv"
SCHEMA_PATH = BASE_DIR / "schemas" / "schema_v2.json"


def validate_schema(data_path, schema_path):

    df = pd.read_csv(data_path)
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]

    with open(schema_path, "r") as file:
        expected_schema = json.load(file)

    actual_columns = set(df.columns)
    expected_columns = set(expected_schema.keys())

    missing_columns = expected_columns - actual_columns
    unexpected_columns = actual_columns - expected_columns

    actual_schema = {
        column: str(df[column].dtype)
        for column in df.columns
    }

    type_mismatches = {}

    for column in expected_columns.intersection(actual_columns):
        if expected_schema[column] != actual_schema[column]:
            type_mismatches[column] = {
                "expected": expected_schema[column],
                "actual": actual_schema[column]
            }

    print("\n========== SCHEMA VALIDATION ==========")

    print("\nMissing Columns:", missing_columns or "None")
    print("Unexpected Columns:", unexpected_columns or "None")
    print("Data Type Mismatches:", type_mismatches or "None")

    if not missing_columns and not unexpected_columns and not type_mismatches:
        print("\nSchema Validation: PASSED")
    else:
        print("\nSchema Validation: FAILED")


if __name__ == "__main__":
    validate_schema(DATA_PATH, SCHEMA_PATH)
