# pyrefly: ignore[missing-import]
from pyspark.sql import SparkSession
# Membuat Spark Session
spark = (
    SparkSession.builder
    .appName("TheLook-Spark-Test")
    .master("spark://spark-master:7077")
    .getOrCreate()
)

# Membuat data contoh
data = [
    (1, "Rhonda", "South Korea", 62),
    (2, "Bonnie", "Brasil", 18),
    (3, "Shelly", "Brasil", 36),
    (4, "Cody", "United States", 59)
]

columns = ["customer_id", "first_name", "country", "age"]

df = spark.createDataFrame(data, columns)

# Menampilkan data
df.show()

# Menghitung jumlah customer
print("Total Customer:", df.count())

# Menghentikan Spark Session
spark.stop()
