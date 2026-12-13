
import json
from pathlib import Path
# pyrefly: ignore[missing-import]
from google.cloud import bigquery

PROJECT_ID = "agile-extension-510003-j0"

BASE_DIR = Path("/opt/airflow/spark-apps")

BRONZE_FILE = BASE_DIR / "users_bronze.jsonl"
HISTORY_FILE = BASE_DIR / "dim_customer_history.jsonl"

BRONZE_QUERY = """
SELECT
    id,
    first_name,
    last_name,
    email,
    age,
    gender,
    state,
    street_address,
    postal_code,
    city,
    country,
    latitude,
    longitude,
    traffic_source,
    created_at
FROM `agile-extension-510003-j0.thelook_bronze.users`
"""

HISTORY_QUERY = """
SELECT
    customer_key,
    customer_id,
    first_name,
    last_name,
    email,
    age,
    gender,
    state,
    street_address,
    postal_code,
    city,
    country,
    latitude,
    longitude,
    traffic_source,
    created_at,
    record_hash,
    effective_from,
    effective_to,
    is_current
FROM `agile-extension-510003-j0.thelook_silver.dim_customer`
"""


def export_to_jsonl(client, query, output_file):
    rows = client.query(query).result()

    total = 0

    with output_file.open("w", encoding="utf-8") as file:
        for row in rows:
            record = dict(row.items())
            file.write(json.dumps(record, default=str) + "\n")
            total += 1

    print(f"{output_file.name}: {total} baris")
    return total


def main():
    client = bigquery.Client(project=PROJECT_ID)

    BASE_DIR.mkdir(parents=True, exist_ok=True)

    print("=== EXTRACT THELOOK CUSTOMER ===")

    print("\n1. Extract Bronze Users")
    bronze_total = export_to_jsonl(
        client,
        BRONZE_QUERY,
        BRONZE_FILE
    )

    print("\n2. Extract Silver Customer History")
    history_total = export_to_jsonl(
        client,
        HISTORY_QUERY,
        HISTORY_FILE
    )

    print("\n=== EXTRACT SELESAI ===")
    print("Bronze:", bronze_total)
    print("History:", history_total)


if __name__ == "__main__":
    main()
