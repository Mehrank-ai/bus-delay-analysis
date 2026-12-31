"""Step 5.4. Store window results in Parquet with a checkpoint, then restart.

Usage: python streaming/s4_parquet.py --once     (run it, copy more files, run it again)
       python streaming/s4_parquet.py --count    (row count and duplicate check)
"""
import sys

from stream_common import *  # noqa: F403

OUT = f"{BASE}/stream_out/daily"
once = "--once" in sys.argv
spark = get_spark(f"busdelay-stream4-{USERNAME}")
stamp("5.4")
if "--count" not in sys.argv:
    s = cl.clean_spark(read_stream(spark).withWatermark("occurred_on", "2 days"))
    w = (s.groupBy(F.window("occurred_on", "1 day"), "boro_clean")
          .agg(F.sum("students_clean").alias("students"), F.count("*").alias("incidents"))
          .select(F.col("window.start").alias("day"), "boro_clean", "students", "incidents"))
    q = trigger(w.writeStream.outputMode("append").format("parquet").option("path", OUT)
                .option("checkpointLocation", f"{BASE}/checkpoints/daily"), once).start()
    run(q, once)
r = spark.read.parquet(OUT)
n, distinct = r.count(), r.select("day", "boro_clean").distinct().count()
print(f"Rows: {n:,} | different day and borough pairs: {distinct:,} | duplicates: {n - distinct}")
print("Last day written:", r.agg(F.date_format(F.max("day"), "yyyy-MM-dd")).first()[0])
