
from google.cloud import bigquery

PROJECT_ID = "agile-extension-510003-j0"

client = bigquery.Client(project=PROJECT_ID)

query = """
SELECT
  1 AS koneksi_berhasil,
  CURRENT_TIMESTAMP() AS waktu_pengecekan
"""

result = client.query(query).result()

for row in result:
    print("Koneksi BigQuery berhasil!")
    print("Hasil:", row.koneksi_berhasil)
    print("Waktu:", row.waktu_pengecekan)
