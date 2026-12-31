"""Step 5.3. Students on delayed buses per borough in 1-day windows.

Usage: python streaming/s3_windows.py update|append [--once] [--window "7 days"] [--run name]
Use a new --run name (a new checkpoint folder) whenever you change the window.
"""
import sys

from stream_common import *  # noqa: F403

mode = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("update", "append") else "update"
once = "--once" in sys.argv
arg = lambda name, default: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default  # noqa: E731
size, name = arg("--window", "1 day"), arg("--run", "a")
spark = get_spark(f"busdelay-stream3-{USERNAME}")
stamp(f"5.3 {mode}, window {size}")
s = cl.clean_spark(read_stream(spark).withWatermark("occurred_on", "2 days"))
w = (s.groupBy(F.window("occurred_on", size), "boro_clean")
      .agg(F.sum("students_clean").alias("students"), F.count("*").alias("incidents"))
      .select("window.start", "window.end", "boro_clean", "students", "incidents"))
q = trigger(w.writeStream.outputMode(mode).format("console").option("numRows", 12).option("truncate", False)
            .option("checkpointLocation", f"{BASE}/checkpoints/windows_{mode}_{name}"), once).start()
run(q, once)
