
import sys

# pyrefly: ignore[missing-import]
import pendulum

# pyrefly: ignore[missing-import]
from airflow.decorators import dag, task

# pyrefly: ignore[missing-import]
from airflow.providers.standard.operators.trigger_dagrun import (
    TriggerDagRunOperator
)

# =====================================================
# MODULE PATH
# =====================================================

# Mengakses modul ETL dan Audit Logger TheLook
sys.path.insert(0, "/opt/airflow/thelook_pipeline")

# pyrefly: ignore[missing-import]
import main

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

@dag(
    dag_id="thelook_ecommerce_etl",
    description="ETL TheLook Ecommerce: Bronze to Silver to Gold",
    start_date=pendulum.datetime(2026, 1, 1, tz="Asia/Jakarta"),
    schedule="0 2 * * *",
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
    tags=["thelook", "ecommerce", "bigquery", "etl"],
)
def thelook_ecommerce_etl():

    # =================================================
    # TASK 1: CHECK BIGQUERY CONNECTION
    # =================================================

    @task
    def check_connection():
        """Memeriksa koneksi ke BigQuery."""

        print("=" * 50)
        print("CHECK BIGQUERY CONNECTION")
        print("=" * 50)

        client = main.create_bigquery_client()
        result = main.test_bigquery_connection(client)

        print(f"Connection result: {result}")

        return result

    # =================================================
    # TASK 2: EXTRACT / VALIDATE BRONZE
    # =================================================

    @task
    def extract_bronze():
        """Memeriksa jumlah baris seluruh tabel Bronze."""

        print("=" * 50)
        print("BRONZE MONITORING SUMMARY")
        print("=" * 50)

        client = main.create_bigquery_client()
        result = main.extract_bronze_tables(client)

        total_tables = result["total_tables"]
        total_rows = result["total_rows"]
        duration = result["duration_seconds"]
        tables = result["tables"]

        print(f"Status       : {result['status']}")
        print(f"Total Tables : {total_tables}")
        print(f"Total Rows   : {total_rows:,}")
        print(f"Duration     : {duration} seconds")

        for table_name, rows in tables.items():
            print(f"{table_name}: {rows:,} rows")

        return result

    # =================================================
    # TASK 3: TRIGGER SPARK DAG
    # =================================================

    trigger_spark = TriggerDagRunOperator(
        task_id="trigger_spark_dag",
        trigger_dag_id="thelook_spark_dag",
        wait_for_completion=True,
        poke_interval=30,
        allowed_states=["success"],
        failed_states=["failed"],
    )

    # =================================================
    # TASK 4: TRANSFORM BRONZE TO SILVER
    # =================================================

    @task
    def transform_silver():
        """Menjalankan stored procedure Silver dan validasi."""

        print("=" * 50)
        print("SILVER TRANSFORMATION SUMMARY")
        print("=" * 50)

        client = main.create_bigquery_client()
        result = main.transform_silver(client)

        procedure = result["procedure"]
        validation = result["validation"]

        print(f"Status       : {result['status']}")
        print(f"Procedure    : {procedure['procedure']}")
        print(f"Total Tables : {validation['total_tables']}")
        print(f"Total Rows   : {validation['total_rows']:,}")
        print(f"Duration     : {result['duration_seconds']} seconds")

        for table_name, rows in validation["tables"].items():
            print(f"{table_name}: {rows:,} rows")

        return result

    # =================================================
    # TASK 5: TRANSFORM SILVER TO GOLD
    # =================================================

    @task
    def transform_gold():
        """Menjalankan stored procedure Gold dan validasi."""

        print("=" * 50)
        print("GOLD TRANSFORMATION SUMMARY")
        print("=" * 50)

        client = main.create_bigquery_client()
        result = main.transform_gold(client)

        procedure = result["procedure"]
        validation = result["validation"]

        print(f"Status       : {result['status']}")
        print(f"Procedure    : {procedure['procedure']}")
        print(f"Total Tables : {validation['total_tables']}")
        print(f"Total Rows   : {validation['total_rows']:,}")
        print(f"Duration     : {result['duration_seconds']} seconds")

        for table_name, rows in validation["tables"].items():
            print(f"{table_name}: {rows:,} rows")

        return result

    # =================================================
    # TASK DEPENDENCIES
    # =================================================

    connection = check_connection()
    extraction = extract_bronze()
    silver = transform_silver()
    gold = transform_gold()

    connection >> extraction >> trigger_spark >> silver >> gold


# =====================================================
# DAG REGISTRATION
# =====================================================

thelook_ecommerce_etl()
