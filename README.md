# TheLook Ecommerce ETL Pipeline

An end-to-end ETL pipeline project using Apache Airflow, Apache Spark, and Google BigQuery to process TheLook Ecommerce dataset.

## Technologies
- Python
- Apache Airflow 3.4.0
- Apache Spark 3.5.10
- Docker
- Google BigQuery
- SQL
- Looker Studio (for data visualization, if implemented)

## Pipeline Architecture

The pipeline consists of three main layers:

- **Bronze:** Extracts raw data from the source and stores it in BigQuery.
- **Silver:** Processes and transforms data using Apache Spark and BigQuery.
- **Gold:** Produces curated data for analytical purposes.

## Workflow Orchestration

Apache Airflow manages the ETL workflow through two DAGs:

- `thelook_ecommerce_etl`
- `thelook_spark_dag`

## Audit Logging

An audit logging mechanism is implemented using Airflow callbacks:

- SUCCESS
- FAILED
- RETRY

Execution information is stored in the BigQuery table `thelook_audit.audit_etl_log`, including task ID, execution time, duration, status, error message, and traceback.

## Project Objectives

- Build an orchestrated ETL pipeline.
- Process ecommerce data using Apache Spark and BigQuery.
- Implement task execution monitoring through audit logging.
- Maintain execution history for troubleshooting and monitoring.

## Author

Marshell Leota Timang
