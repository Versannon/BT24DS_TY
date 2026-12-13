import os
import sys

# Set Python worker paths for Windows PySpark
os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql.functions import avg, count, sum

# 1. Initialize SparkSession
spark = SparkSession.builder \
    .appName("MySparkApp") \
    .master("local[*]") \
    .config("spark.driver.bindAddress", "127.0.0.1") \
    .getOrCreate()

# Suppress verbose INFO logs for clean terminal output
spark.sparkContext.setLogLevel("ERROR")

# 2. Define Employee Dataset
columns = ["ID", "Name", "Department", "Salary"]
data = [
    (1, "Rahul", "IT", 50000),
    (2, "Amit", "HR", 35000),
    (3, "Priya", "IT", 60000),
    (4, "Sneha", "Finance", 45000),
    (5, "Rohan", "HR", 40000),
    (6, "Neha", "Finance", 55000)
]

# 3. Create DataFrame
df = spark.createDataFrame(data, columns)
print("=== Initial Employee DataFrame ===")
df.show()

# 4. Transformations
print("=== 1. Select Columns: Name, Salary ===")
df.select("Name", "Salary").show()

print("=== 2. Filter Employees (Salary > 45000) ===")
df.filter(df.Salary > 45000).show()

print("=== 3. Sort by Salary Descending ===")
df.orderBy("Salary", ascending=False).show()

print("=== 4. Add Derived Column: 10% Bonus ===")
df.withColumn("Bonus", df.Salary * 0.10).show()

print("=== 5. Remove Duplicates ===")
df.distinct().show()

print("=== 6. Department-level Aggregations ===")
df.groupBy("Department").agg(
    count("ID").alias("Total_Employees"),
    avg("Salary").alias("Average_Salary"),
    sum("Salary").alias("Total_Salary")
).show()

spark.stop()
