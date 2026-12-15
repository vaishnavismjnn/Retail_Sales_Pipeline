FROM apache/airflow:3.4.0

USER airflow

RUN pip install --no-cache-dir \
    pandas \
    sqlalchemy \
    psycopg2-binary \
    pyarrow \
    boto3 \
    python-dotenv \
    openpyxl \
    pendulum \
    apache-airflow-providers-standard