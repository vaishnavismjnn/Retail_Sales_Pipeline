
import argparse
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

SCRIPTS = {
    "exploration": "data_exploration.py",
    "cleaning": "Data_cleaning.py",
    "transformation": "data transformation.py",
    "quality": "data quality.py",
    "loading": "load_data_topostgersql.py",
    "parquet": "parquet_processing.py",
    "s3_upload": "upload_to_s3.py",
    "warehouse": "warehouse_load.py"
}

parser = argparse.ArgumentParser(
    description="Retail Sales Data Pipeline"
)

parser.add_argument(
    "--step",
    choices=[*SCRIPTS.keys(), "all"],
    default="all",
    help="Select pipeline step"
)

args = parser.parse_args()

steps = list(SCRIPTS.keys()) if args.step == "all" else [args.step]

for step in steps:
    script_path = PROJECT_DIR / "scripts" / SCRIPTS[step]

    print(f"\nRunning: {step}")

    subprocess.run(
        [sys.executable, str(script_path)],
        check=True,
        cwd=PROJECT_DIR
    )

print("\nPipeline execution completed.")
