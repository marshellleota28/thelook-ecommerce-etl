
from datetime import datetime
import sys

# pyrefly: ignore[missing-import]
from airflow import DAG

# pyrefly: ignore[missing-import]
from airflow.providers.standard.operators.bash import BashOperator

# =====================================================
# MODULE PATH
# =====================================================

# Mengakses modul Audit Logger
sys.path.insert(0, "/opt/airflow/thelook_pipeline")

# pyrefly: ignore[missing-import]
from audit_logger import (
    audit_success_callback,
    audit_failure_callback,
    audit_retry_callback,
)


# =====================================================
# DEFAULT ARGUMENTS / AUDIT CALLBACKS
# =====================================================

default_args = {
    "on_success_callback": audit_success_callback,
    "on_failure_callback": audit_failure_callback,
    "on_retry_callback": audit_retry_callback,
}


# =====================================================
# DAG CONFIGURATION
# =====================================================

with DAG(
    dag_id="thelook_spark_dag",
    description="ETL TheLook Ecommerce menggunakan Airflow dan Apache Spark",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    default_args=default_args,
    tags=["thelook", "spark", "bigquery", "etl"],
) as dag:

    # =================================================
    # TASK 1: EXTRACT USERS BRONZE
    # =================================================

    extract_bronze = BashOperator(
        task_id="extract_users_bronze",
        bash_command=(
            "python /opt/airflow/spark-apps/extract_users_bronze.py"
        ),
    )

    # =================================================
    # TASK 2: TRANSFORM USERS USING SPARK
    # =================================================

    transform_spark = BashOperator(
        task_id="transform_users_spark",
        bash_command="""
            export PYSPARK_PYTHON=/usr/bin/python3.10
            export PYSPARK_DRIVER_PYTHON=/usr/bin/python3.10

            export PYTHONPATH=/opt/spark/python/lib/pyspark.zip:/opt/spark/python/lib/py4j-0.10.9.7-src.zip

            spark-submit \
                --master spark://spark-master:7077 \
                --conf spark.pyspark.python=/usr/bin/python3.10 \
                --conf spark.pyspark.driver.python=/usr/bin/python3.10 \
                /opt/airflow/spark-apps/spark_transform_users.py
        """,
    )

    # =================================================
    # TASK 3: LOAD USERS TO SILVER
    # =================================================

    load_silver = BashOperator(
        task_id="load_users_silver",
        bash_command=(
            "python /opt/airflow/spark-apps/load_users_silver.py"
        ),
    )

    # =================================================
    # TASK DEPENDENCIES
    # =================================================

    extract_bronze >> transform_spark >> load_silver
