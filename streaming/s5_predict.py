"""Step 5.5. Join the stream with the lookup table and predict each delay.

Usage: python streaming/s5_predict.py [--once]
"""
import json
import sys

from stream_common import *  # noqa: F403
from pyspark.ml import PipelineModel  # noqa: E402
from features import KEYS, add_features  # noqa: E402

once = "--once" in sys.argv
spark = get_spark(f"busdelay-stream5-{USERNAME}")
stamp("5.5")
lookup = spark.read.csv(f"{BASE}/lookup/borough", header=True, inferSchema=True)
weather = spark.read.csv(f"{BASE}/lookup/weather.csv", header=True, inferSchema=True).withColumn("date", F.to_date("date"))
hist = {k: spark.read.parquet(f"{BASE}/features/hist_{k}") for k in KEYS}
avg = json.load(open(ROOT / "data/processed/metrics.json"))["default_avg"]
s = cl.clean_spark(read_stream(spark).withWatermark("occurred_on", "2 days"))
s = add_features(s, weather, hist, avg).join(F.broadcast(lookup), F.col("boro_clean") == F.col("boro_name"), "left")
p = PipelineModel.load(f"{BASE}/models/regression").transform(s)
q = trigger(p.select("occurred_on", "company_clean", "boro_clean", "area_type", "latitude", "delay_minutes",
                     F.round("prediction", 1).alias("predicted")).writeStream.format("console")
            .option("numRows", 8).option("truncate", False), once).start()
run(q, once)
