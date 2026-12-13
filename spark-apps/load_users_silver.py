from pathlib import Path

# pyrefly: ignore[missing-import]
from google.cloud import bigquery

PROJECT_ID = "agile-extension-510003-j0"

DATASET_ID = "thelook_silver"
TABLE_ID = "dim_customer"

INPUT_DIR = Path(
    "/opt/airflow/spark-apps/dim_customer_output"
)


def main():
    client = bigquery.Client(project=PROJECT_ID)

    destination = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

    if not INPUT_DIR.exists() or not INPUT_DIR.is_dir():
        raise FileNotFoundError(
            f"Folder hasil Spark tidak ditemukan: {INPUT_DIR}"
        )

    part_files = sorted(INPUT_DIR.glob("part-*.json"))
    if not part_files:
        raise FileNotFoundError(
            f"File part-*.json hasil Spark tidak ditemukan di: {INPUT_DIR}"
        )

    existing_table = client.get_table(destination)

    print("Memuat hasil Spark ke BigQuery Silver...")
    print("Folder output:", INPUT_DIR)
    print("Jumlah file part:", len(part_files))

    for index, part_file in enumerate(part_files):
        write_disposition = (
            bigquery.WriteDisposition.WRITE_TRUNCATE
            if index == 0
            else bigquery.WriteDisposition.WRITE_APPEND
        )

        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
            schema=existing_table.schema,
            autodetect=False,
            write_disposition=write_disposition,
        )

        with part_file.open("rb") as file:
            job = client.load_table_from_file(
                file,
                destination,
                job_config=job_config,
            )

        job.result()

    table = client.get_table(destination)

    print("Load berhasil!")
    print("Tabel:", destination)
    print("Jumlah baris:", table.num_rows)


if __name__ == "__main__":
    main()
