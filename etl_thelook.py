
# ==========================================
# THELOOK ECOMMERCE - DATA ENGINEERING ETL
# Step 1: Extract dan validasi data CSV
# ==========================================

import logging
from pathlib import Path

import pandas as pd


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILES = {
    "distribution_centers": "distribution_centers.csv",
    "events": "events.csv",
    "inventory_items": "inventory_items.csv",
    "order_items": "order_items.csv",
    "orders": "orders.csv",
    "products": "products.csv",
    "users": "users.csv",
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


# ==========================================
# 2. EXTRACT DATA
# ==========================================

def extract_data():
    """Membaca seluruh file CSV dari folder proyek."""

    extracted_data = {}

    for table_name, file_name in DATA_FILES.items():
        file_path = BASE_DIR / file_name

        if not file_path.exists():
            raise FileNotFoundError(
                f"File tidak ditemukan: {file_path}"
            )

        df = pd.read_csv(file_path)

        extracted_data[table_name] = df

        logger.info(
            "%s berhasil dibaca: %s baris, %s kolom",
            table_name,
            len(df),
            len(df.columns),
        )

    return extracted_data


# ==========================================
# 3. VALIDATE DATA
# ==========================================

def validate_data(extracted_data):
    """Memeriksa struktur dasar data yang dibaca."""
    logger.info("Memulai validasi kualitas data...")
    validation_report = {}
    for table_name, df in extracted_data.items():
        # 1. Memeriksa tabel kosong
        if df.empty:
            raise ValueError(
                f"Tabel {table_name} kosong."
            )
        # 2. Memeriksa nama kolom duplikat
        duplicate_columns = df.columns[
            df.columns.duplicated()
        ].tolist()
        if duplicate_columns:
            raise ValueError(
                f"Kolom duplikat pada {table_name}: "
                f"{duplicate_columns}"
            )
        # 3. Memeriksa missing values
        missing_values = df.isnull().sum()
        total_missing = int(
            missing_values.sum()
        )
        # 4. Memeriksa duplicate records
        duplicate_rows = int(
            df.duplicated().sum()
        )
        # 5. Menghitung jumlah baris dan kolom
        total_rows = len(df)
        total_columns = len(df.columns)
        validation_report[table_name] = {
            "total_rows": total_rows,
            "total_columns": total_columns,
            "missing_values": total_missing,
            "duplicate_rows": duplicate_rows,
        }
        logger.info(
            "%s | Rows: %s | Columns: %s | "
            "Missing: %s | Duplicates: %s",
            table_name,
            total_rows,
            total_columns,
            total_missing,
            duplicate_rows,
        )
    logger.info("Validasi kualitas data selesai.")
    return validation_report
# ==========================================
# 4. MAIN PROGRAM
# ==========================================
def main():
    logger.info("=== THELOOK ETL DIMULAI ===")

    # Extract
    extracted_data = extract_data()

    # Validate
    validation_report = validate_data(extracted_data)

    # Analisis Missing Values Products
    products_df = extracted_data["products"]
    missing_products = (
        products_df.isnull()
        .sum()
        .reset_index()
    )
    # Memeriksa baris products yang tidak memiliki nama
    missing_name = products_df[
        products_df["name"].isnull()
    ]
    print("\n=== DATA PRODUCTS TANPA NAME ===")
    print(missing_name.to_string(index=False))
    # Memeriksa baris products yang tidak memiliki brand
    missing_brand = products_df[
        products_df["brand"].isnull()
    ]
    print("\n=== DATA PRODUCTS TANPA BRAND ===")
    print(missing_brand.to_string(index=False))
    
    missing_products.columns = [
        "column_name",
        "missing_count"
    ]

    missing_products = missing_products[
        missing_products["missing_count"] > 0
    ]

    print("\n=== MISSING VALUES: PRODUCTS ===")
    print(missing_products)

    logger.info("=== THELOOK ETL SELESAI ===")

if __name__ == "__main__":
    main()