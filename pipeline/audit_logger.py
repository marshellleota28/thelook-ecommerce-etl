import logging
import traceback
from datetime import datetime, timezone

# pyrefly: ignore[missing-import]
from google.cloud import bigquery


# =====================================================
# BIGQUERY AUDIT CONFIGURATION
# =====================================================

PROJECT_ID = "agile-extension-510003-j0"

AUDIT_TABLE = (
    f"{PROJECT_ID}.thelook_audit.audit_etl_log"
)

logger = logging.getLogger(__name__)


# =====================================================
# HELPER: FORMAT DATETIME
# =====================================================

def format_datetime(value):
    if value is None:
        return None

    return value.isoformat()


# =====================================================
# HELPER: CREATE BIGQUERY CLIENT
# =====================================================

def create_audit_client():
    return bigquery.Client(project=PROJECT_ID)


# =====================================================
# MAIN FUNCTION: SAVE AUDIT LOG
# =====================================================

def save_audit_log(context, status):
    """
    Menyimpan informasi eksekusi task Airflow
    ke BigQuery menggunakan BigQuery Load Job.
    """

    try:
        ti = context["task_instance"]

        exception = context.get("exception")

        start_time = ti.start_date
        end_time = ti.end_date

        duration = None

        if start_time and end_time:
            duration = (
                end_time - start_time
            ).total_seconds()

        error_message = None
        error_traceback = None

        if exception:
            error_message = str(exception)

            error_traceback = "".join(
                traceback.format_exception(
                    type(exception),
                    exception,
                    exception.__traceback__,
                )
            )

        row = {
            "execution_id": (
                f"{ti.dag_id}_{ti.run_id}_{ti.task_id}_"
                f"{ti.map_index}_{ti.try_number}"
            ),
            "dag_id": ti.dag_id,
            "run_id": ti.run_id,
            "task_id": ti.task_id,
            "map_index": ti.map_index,
            "try_number": ti.try_number,

            "start_time": format_datetime(start_time),
            "end_time": format_datetime(end_time),
            "duration_seconds": duration,

            "status": status,

            "error_message": error_message,
            "error_traceback": error_traceback,
            "log_url": ti.log_url,

            "recorded_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }

        client = create_audit_client()

        schema = [
            bigquery.SchemaField("execution_id", "STRING"),
            bigquery.SchemaField("dag_id", "STRING"),
            bigquery.SchemaField("run_id", "STRING"),
            bigquery.SchemaField("task_id", "STRING"),
            bigquery.SchemaField("map_index", "INTEGER"),
            bigquery.SchemaField("try_number", "INTEGER"),

            bigquery.SchemaField("start_time", "TIMESTAMP"),
            bigquery.SchemaField("end_time", "TIMESTAMP"),
            bigquery.SchemaField("duration_seconds", "FLOAT"),

            bigquery.SchemaField("status", "STRING"),

            bigquery.SchemaField("error_message", "STRING"),
            bigquery.SchemaField("error_traceback", "STRING"),
            bigquery.SchemaField("log_url", "STRING"),

            bigquery.SchemaField("recorded_at", "TIMESTAMP"),
        ]

        job_config = bigquery.LoadJobConfig(
            schema=schema,
            write_disposition="WRITE_APPEND",
        )

        job = client.load_table_from_json(
            [row],
            AUDIT_TABLE,
            job_config=job_config,
        )

        job.result()

        logger.info(
            "Audit log saved: %s | %s | %s",
            ti.dag_id,
            ti.task_id,
            status,
        )

    except Exception:
        # Jangan sampai kegagalan audit logger
        # menutupi error asli dari task Airflow.
        logger.exception(
            "Failed to save Airflow audit log to BigQuery"
        )


# =====================================================
# AIRFLOW CALLBACKS
# =====================================================

def audit_success_callback(context):
    save_audit_log(
        context,
        status="SUCCESS",
    )


def audit_failure_callback(context):
    save_audit_log(
        context,
        status="FAILED",
    )


def audit_retry_callback(context):
    save_audit_log(
        context,
        status="RETRY",
    )