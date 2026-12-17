
import json
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).parent
SCHEMA_DIR = BASE_DIR / "schemas"

VERSION_REGISTRY = SCHEMA_DIR / "schema_registry.json"


def load_schema(version):

    schema_path = SCHEMA_DIR / f"schema_{version}.json"

    if not schema_path.exists():
        print(f"Schema {version} does not exist.")
        return None

    with open(schema_path, "r") as file:
        return json.load(file)


def register_version(version, description):

    schema = load_schema(version)

    if schema is None:
        return

    if VERSION_REGISTRY.exists():
        with open(VERSION_REGISTRY, "r") as file:
            registry = json.load(file)
    else:
        registry = {}

    registry[version] = {
        "description": description,
        "columns": len(schema),
        "schema_file": f"schema_{version}.json",
        "registered_at": datetime.now().isoformat()
    }

    with open(VERSION_REGISTRY, "w") as file:
        json.dump(registry, file, indent=4)

    print(f"{version} registered successfully.")


def display_versions():

    if not VERSION_REGISTRY.exists():
        print("No schema versions registered.")
        return

    with open(VERSION_REGISTRY, "r") as file:
        registry = json.load(file)

    print("\n========== SCHEMA VERSION REGISTRY ==========")

    for version, details in registry.items():

        print(f"\nVersion: {version}")
        print(f"Description: {details['description']}")
        print(f"Number of Columns: {details['columns']}")
        print(f"Schema File: {details['schema_file']}")
        print(f"Registered At: {details['registered_at']}")


if __name__ == "__main__":

    register_version(
        "v1",
        "Original retail dataset with 11 columns"
    )

    register_version(
        "v2",
        "Updated retail dataset with Discount and Payment_Method"
    )

    display_versions()
