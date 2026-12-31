"""Check that the pandas and PySpark delay rules agree on awkward values.

Run:  python tests/test_cleaning.py
"""
import pathlib
import sys

sys.path.append(str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from pyspark.sql import SparkSession  # noqa: E402

import cleaning as cl  # noqa: E402

EXPECTED = {
    "16-30 Min": 23.0, "61-90Min": 75.5, "Morethan90": 105.0, "Upto15Min": 7.5,
    "0-15 Min": 7.5, "30 MINS.": 30.0, "30MINS": 30.0, "20": 20.0,
    "25 minutes": 25.0, "1 hour": 60.0, "1 HR 15 MIN": 75.0, "2HRS": 120.0,
    "30 - 45 mins": 37.5, "unknown": None, "": None, None: None,
}
spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
rows = spark.createDataFrame([(k,) for k in EXPECTED], "t string")
got = {r.t: r.m for r in rows.withColumn("m", cl.delay_minutes_col("t")).collect()}
bad = [(k, v, cl.delay_minutes(k), got[k]) for k, v in EXPECTED.items()
       if not (cl.delay_minutes(k) == v == got[k])]
print("All delay rules agree" if not bad else f"PROBLEMS: {bad}")
spark.stop()
sys.exit(bool(bad))
