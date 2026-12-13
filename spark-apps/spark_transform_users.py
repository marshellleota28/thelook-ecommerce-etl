
from pathlib import Path
from functools import reduce

# pyrefly: ignore[missing-import]
from pyspark.sql import SparkSession

# pyrefly: ignore[missing-import]
from pyspark.sql.functions import (
    col,
    trim,
    lower,
    sha2,
    concat,
    lit,
    when,
    current_timestamp,
    to_json,
    struct,
    upper
)


# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = Path("/opt/airflow/spark-apps")

BRONZE_FILE = str(BASE_DIR / "users_bronze.jsonl")
HISTORY_FILE = str(BASE_DIR / "dim_customer_history.jsonl")
OUTPUT_DIR = str(BASE_DIR / "dim_customer_output")


CUSTOMER_COLUMNS = [
    "first_name",
    "last_name",
    "email",
    "age",
    "gender",
    "state",
    "street_address",
    "postal_code",
    "city",
    "country",
    "latitude",
    "longitude",
    "traffic_source"
]


OUTPUT_COLUMNS = [
    "customer_key",
    "customer_id",
    "first_name",
    "last_name",
    "email",
    "age",
    "gender",
    "state",
    "street_address",
    "postal_code",
    "city",
    "country",
    "latitude",
    "longitude",
    "traffic_source",
    "created_at",
    "record_hash",
    "effective_from",
    "effective_to",
    "is_current"
]


def main():

    spark = (
        SparkSession.builder
        .appName("TheLook-Customer-SCD2")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    try:

        print("=== THELOOK CUSTOMER TRANSFORMATION ===")

        # 1. Membaca data Bronze dan histori Silver
        bronze = spark.read.json(BRONZE_FILE)
        history = spark.read.json(HISTORY_FILE)

        print("Bronze:", bronze.count())
        print("History:", history.count())

        # 2. Membersihkan data Bronze
        source = (
            bronze
            .withColumn("first_name", trim(col("first_name")))
            .withColumn("last_name", trim(col("last_name")))
            .withColumn("email", lower(trim(col("email"))))
            .filter(col("id").isNotNull())
            .dropDuplicates(["id"])
        )

        print("Data setelah cleaning:", source.count())

        # 3. Mengambil customer yang masih aktif
        current = history.filter(col("is_current") == True)

        # 4. Membandingkan data terbaru dengan histori aktif
        joined = (
            source.alias("s")
            .join(
                current.alias("h"),
                col("s.id") == col("h.customer_id"),
                "inner"
            )
        )

        same_conditions = [
            col(f"s.{field}").eqNullSafe(col(f"h.{field}"))
            for field in CUSTOMER_COLUMNS
        ]

        same_data = reduce(
            lambda a, b: a & b,
            same_conditions
        )

        changed_ids = (
            joined
            .filter(~same_data)
            .select(col("s.id").alias("customer_id"))
            .distinct()
        )

        # 5. Mencari customer baru
        new_ids = (
            source.alias("s")
            .join(
                current.select("customer_id").alias("h"),
                col("s.id") == col("h.customer_id"),
                "left_anti"
            )
            .select(col("s.id").alias("customer_id"))
        )

        # 6. Menggabungkan customer baru dan yang berubah
        update_ids = (
            new_ids
            .unionByName(changed_ids)
            .distinct()
        )

        new_customers = (
            source.alias("s")
            .join(
                update_ids.alias("u"),
                col("s.id") == col("u.customer_id"),
                "inner"
            )
            .select("s.*")
        )

        # 7. Menutup versi lama yang mengalami perubahan
        closed_history = (
            history.alias("h")
            .join(
                changed_ids.alias("c"),
                col("h.customer_id") == col("c.customer_id"),
                "left"
            )
            .select(
                *[
                    col(f"h.{field}")
                    for field in OUTPUT_COLUMNS
                    if field not in ["effective_to", "is_current"]
                ],

                when(
                    col("c.customer_id").isNotNull()
                    & col("h.is_current"),
                    current_timestamp().cast("string")
                )
                .otherwise(col("h.effective_to"))
                .alias("effective_to"),

                when(
                    col("c.customer_id").isNotNull()
                    & col("h.is_current"),
                    lit(False)
                )
                .otherwise(col("h.is_current"))
                .alias("is_current")
            )
        )

        # 8. Membuat versi baru customer
        new_customers = new_customers.withColumn(
            "record_hash",
            upper(
                sha2(
                    to_json(
                        struct(*[
                            col(field)
                            for field in CUSTOMER_COLUMNS
                        ])
                    ),
                    256
                )
            )
        )

        new_customers = (
            new_customers
            .withColumn(
                "customer_key",
                upper(
                    sha2(
                        concat(
                            col("id").cast("string"),
                            lit("|"),
                            col("record_hash")
                        ),
                        256
                    )
                )
            )
            .withColumn("customer_id", col("id"))
            .withColumn(
                "effective_from",
                current_timestamp().cast("string")
            )
            .withColumn(
                "effective_to",
                lit(None).cast("string")
            )
            .withColumn("is_current", lit(True))
            .select(*OUTPUT_COLUMNS)
        )

        # 9. Menggabungkan histori lama dan versi baru
        result = closed_history.unionByName(new_customers)

        print("Jumlah histori akhir:", result.count())
        print("Customer baru/berubah:", update_ids.count())

        # 10. Menyimpan hasil transformasi
        # Folder output harus belum ada pada eksekusi pertama.
        result.coalesce(1).write.mode("overwrite").json(OUTPUT_DIR)

        print("Transformasi SCD Type 2 berhasil!")
        print("Output:", OUTPUT_DIR)

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
