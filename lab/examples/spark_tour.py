"""Bronze, silver and gold with PySpark and Delta, on one laptop."""

import sys

from delta import DeltaTable, configure_spark_with_delta_pip
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

root = sys.argv[1]
builder = (
    SparkSession.builder.master("local[2]")
    .config("spark.sql.shuffle.partitions", 2)
    .config("spark.ui.enabled", "false")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config(
        "spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog"
    )
)
spark = configure_spark_with_delta_pip(builder).getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
columns = ["patient_id", "day", "ecog"]

# Bronze: exactly what arrived, mistakes included
rows = [("Asha", 0, 0), ("Leela", 0, 1), ("Leela", 56, 2), ("Leela", 56, 2), ("Meera", 0, 9)]
spark.createDataFrame(rows, columns).write.format("delta").save(f"{root}/bronze")

# Silver: cleaned, one row per patient and day
bronze = spark.read.format("delta").load(f"{root}/bronze")
silver = bronze.filter("ecog BETWEEN 0 AND 5").dropDuplicates(["patient_id", "day"])
silver.write.format("delta").save(f"{root}/silver")

# New visits: MERGE updates a known visit and inserts a new one, so a rerun is safe
new = spark.createDataFrame([("Leela", 56, 3), ("Meera", 0, 1)], columns)
for _ in range(2):
    (
        DeltaTable.forPath(spark, f"{root}/silver")
        .alias("old")
        .merge(new.alias("new"), "old.patient_id = new.patient_id AND old.day = new.day")
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )

# Gold: one row per patient, ready for the model
newest = Window.partitionBy("patient_id").orderBy(F.desc("day"))
gold = (
    spark.read.format("delta")
    .load(f"{root}/silver")
    .withColumn("n", F.row_number().over(newest))
    .filter("n = 1")
    .drop("n")
    .orderBy("patient_id")
)
gold.show()
old = spark.read.format("delta").option("versionAsOf", 0).load(f"{root}/silver")
print("silver rows now:", spark.read.format("delta").load(f"{root}/silver").count())
print("silver rows in version 0:", old.count())
spark.stop()
