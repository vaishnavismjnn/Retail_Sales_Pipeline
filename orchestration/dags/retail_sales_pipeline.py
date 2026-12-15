
import pendulum
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator

PROJECT_PATH = "/opt/retail_project"

with DAG(
    dag_id="retail_sales_pipeline",
    description="Retail Sales Data Engineering Pipeline",
    start_date=pendulum.datetime(2026, 12, 14, tz="Asia/Kolkata"),
    schedule="@daily",
    catchup=False,
    tags=["retail", "data-engineering"],
) as dag:

    exploration = BashOperator(
        task_id="data_exploration",
        bash_command=f"cd {PROJECT_PATH} && python scripts/main.py --step exploration",
    )

    cleaning = BashOperator(
        task_id="data_cleaning",
        bash_command=f"cd {PROJECT_PATH} && python scripts/main.py --step cleaning",
    )

    transformation = BashOperator(
        task_id="data_transformation",
        bash_command=f"cd {PROJECT_PATH} && python scripts/main.py --step transformation",
    )

    quality = BashOperator(
        task_id="data_quality",
        bash_command=f"cd {PROJECT_PATH} && python scripts/main.py --step quality",
    )

    loading = BashOperator(
    task_id="postgresql_loading",
    bash_command=f"export DB_HOST=host.docker.internal && cd {PROJECT_PATH} && python scripts/main.py --step loading",
    )

    parquet = BashOperator(
        task_id="parquet_processing",
        bash_command=f"cd {PROJECT_PATH} && python scripts/main.py --step parquet",
    )

    s3_upload = BashOperator(
        task_id="aws_s3_upload",
        bash_command=f"cd {PROJECT_PATH} && python scripts/main.py --step s3_upload",
    )

    warehouse = BashOperator(
    task_id="warehouse_loading",
    bash_command=f"export DB_HOST=host.docker.internal && cd {PROJECT_PATH} && python scripts/main.py --step warehouse",
    )

    (
        exploration
        >> cleaning
        >> transformation
        >> quality
        >> loading
        >> parquet
        >> s3_upload
        >> warehouse
    )
