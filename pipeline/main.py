
import logging
import os
from datetime import datetime, timezone

from google.cloud import bigquery


# =====================================================
# THELOOK ECOMMERCE - ETL PIPELINE
# Python Orchestration + BigQuery Stored Procedures
# =====================================================

PROJECT_ID = os.getenv(
    "GOOGLE_CLOUD_PROJECT",
    "agile-extension-510003-j0"
)

BRONZE_DATASET = "thelook_bronze"
SILVER_DATASET = "thelook_silver"
GOLD_DATASET = "thelook_gold"

SILVER_PROCEDURE = "sp_run_silver"
GOLD_PROCEDURE = "sp_run_gold"


# =====================================================
# EXPECTED TABLES
# =====================================================

BRONZE_TABLES = [
    "distribution_centers",
    "events",
    "inventory_items",
    "order_items",
    "orders",
    "products",
    "users",
]

SILVER_TABLES = [
    "dim_customer",
    "dim_product",
    "dim_date",
    "dim_distribution_center",
    "fact_orders",
    "fact_order_items",
    "fact_inventory",
    "fact_events",
]

GOLD_TABLES = [
    "gold_monthly_sales",
    "gold_daily_sales",
    "gold_product_performance",
    "gold_category_performance",
    "gold_customer_summary",
    "gold_order_status",
    "gold_traffic_source",
    "gold_distribution_performance",
]


# =====================================================
# LOGGING CONFIGURATION
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger("thelook_pipeline")


# =====================================================
# HELPER FUNCTION
# =====================================================

def get_duration(start_time):
    return round(
        (datetime.now(timezone.utc) - start_time).total_seconds(),
        2
    )


# =====================================================
# 1. BIGQUERY CONNECTION
# =====================================================

def create_bigquery_client():

    logger.info("Menghubungkan ke Google BigQuery...")

    client = bigquery.Client(project=PROJECT_ID)

    logger.info("Koneksi BigQuery berhasil.")

    return client


# =====================================================
# 2. CONNECTION TEST
# =====================================================

def test_bigquery_connection(client):

    query = """
        SELECT
            1 AS connection_status,
            CURRENT_TIMESTAMP() AS checked_at
    """

    result = list(client.query(query).result())

    if not result or result[0].connection_status != 1:
        raise RuntimeError("Pengujian koneksi BigQuery gagal.")

    logger.info("Pengujian koneksi berhasil.")
    logger.info("Waktu pengecekan: %s", result[0].checked_at)

    return {
        "status": "success",
        "checked_at": str(result[0].checked_at),
    }


# =====================================================
# 3. EXTRACT - BRONZE LAYER
# =====================================================

def extract_bronze_tables(client):

    logger.info("=" * 55)
    logger.info("EXTRACT - BRONZE LAYER")
    logger.info("=" * 55)

    start_time = datetime.now(timezone.utc)

    extracted_tables = {}

    for table_name in BRONZE_TABLES:

        table_id = (
            f"{PROJECT_ID}.{BRONZE_DATASET}.{table_name}"
        )

        table = client.get_table(table_id)

        total_rows = table.num_rows

        extracted_tables[table_name] = total_rows

        logger.info(
            "SUCCESS | %s | %s rows",
            table_name,
            f"{total_rows:,}",
        )

    total_rows = sum(extracted_tables.values())

    duration = get_duration(start_time)

    logger.info("Total data Bronze: %s rows", f"{total_rows:,}")
    logger.info("Durasi Extract Bronze: %s detik", duration)

    return {
        "status": "success",
        "total_tables": len(extracted_tables),
        "total_rows": total_rows,
        "duration_seconds": duration,
        "tables": extracted_tables,
    }


# =====================================================
# 4. RUN BIGQUERY STORED PROCEDURE
# =====================================================

def run_stored_procedure(client, dataset, procedure):

    procedure_id = (
        f"{PROJECT_ID}.{dataset}.{procedure}"
    )

    logger.info("Menjalankan procedure: %s", procedure_id)

    query = f"CALL `{procedure_id}`()"

    start_time = datetime.now(timezone.utc)

    job = client.query(query)

    job.result()

    duration = get_duration(start_time)

    logger.info(
        "Procedure berhasil: %s | Durasi: %s detik",
        procedure_id,
        duration,
    )

    return {
        "status": "success",
        "procedure": procedure_id,
        "duration_seconds": duration,
        "job_id": job.job_id,
    }


# =====================================================
# 5. VALIDATE TABLES
# =====================================================

def validate_tables(client, dataset, expected_tables):

    logger.info("=" * 55)
    logger.info("VALIDATION - %s", dataset.upper())
    logger.info("=" * 55)

    validated_tables = {}

    for table_name in expected_tables:

        table_id = (
            f"{PROJECT_ID}.{dataset}.{table_name}"
        )

        table = client.get_table(table_id)

        total_rows = table.num_rows

        if total_rows == 0:
            raise ValueError(
                f"Tabel {table_name} tidak memiliki data."
            )

        validated_tables[table_name] = total_rows

        logger.info(
            "VALID | %s | %s rows",
            table_name,
            f"{total_rows:,}",
        )

    total_rows = sum(validated_tables.values())

    logger.info(
        "Validasi berhasil: %s tabel.",
        len(validated_tables),
    )

    return {
        "status": "success",
        "total_tables": len(validated_tables),
        "total_rows": total_rows,
        "tables": validated_tables,
    }


# =====================================================
# 6. TRANSFORM - BRONZE TO SILVER
# =====================================================

def transform_silver(client):

    logger.info("=" * 55)
    logger.info("TRANSFORM - BRONZE TO SILVER")
    logger.info("=" * 55)

    start_time = datetime.now(timezone.utc)

    procedure_result = run_stored_procedure(
        client,
        SILVER_DATASET,
        SILVER_PROCEDURE,
    )

    validation_result = validate_tables(
        client,
        SILVER_DATASET,
        SILVER_TABLES,
    )

    duration = get_duration(start_time)

    logger.info("TOTAL DATA SILVER: %s rows",
                f"{validation_result['total_rows']:,}")

    logger.info("Durasi Transform Silver: %s detik", duration)

    return {
        "status": "success",
        "procedure": procedure_result,
        "validation": validation_result,
        "duration_seconds": duration,
    }


# =====================================================
# 7. TRANSFORM - SILVER TO GOLD
# =====================================================

def transform_gold(client):

    logger.info("=" * 55)
    logger.info("TRANSFORM - SILVER TO GOLD")
    logger.info("=" * 55)

    start_time = datetime.now(timezone.utc)

    procedure_result = run_stored_procedure(
        client,
        GOLD_DATASET,
        GOLD_PROCEDURE,
    )

    validation_result = validate_tables(
        client,
        GOLD_DATASET,
        GOLD_TABLES,
    )

    duration = get_duration(start_time)

    logger.info("TOTAL DATA GOLD: %s rows",
                f"{validation_result['total_rows']:,}")

    logger.info("Durasi Transform Gold: %s detik", duration)

    return {
        "status": "success",
        "procedure": procedure_result,
        "validation": validation_result,
        "duration_seconds": duration,
    }


# =====================================================
# 8. MAIN PIPELINE
# =====================================================

def main():

    start_time = datetime.now(timezone.utc)

    logger.info("=" * 55)
    logger.info("THELOOK ECOMMERCE ETL PIPELINE STARTED")
    logger.info("=" * 55)

    try:

        client = create_bigquery_client()

        connection_result = test_bigquery_connection(client)

        bronze_result = extract_bronze_tables(client)

        silver_result = transform_silver(client)

        gold_result = transform_gold(client)

        duration = get_duration(start_time)

        pipeline_result = {
            "status": "success",
            "project_id": PROJECT_ID,
            "connection": connection_result,
            "bronze": bronze_result,
            "silver": silver_result,
            "gold": gold_result,
            "total_duration_seconds": duration,
        }

        logger.info("=" * 55)
        logger.info("ETL PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("Total duration: %s seconds", duration)
        logger.info("=" * 55)

        return pipeline_result

    except Exception:

        logger.exception("ETL PIPELINE FAILED")

        raise


# =====================================================
# 9. EXECUTION
# =====================================================

if __name__ == "__main__":
    main()
