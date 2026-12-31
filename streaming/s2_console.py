"""Step 5.2. Print arriving rows. Usage: python streaming/s2_console.py [--once] [--seconds 120]"""
import sys

from stream_common import *  # noqa: F403

once = "--once" in sys.argv
spark = get_spark(f"busdelay-stream2-{USERNAME}")
stamp("5.2")
s = read_stream(spark)
s.printSchema()
q = trigger(s.select("busbreakdown_id", "occurred_on", "boro", "reason", "how_long_delayed").writeStream.format("console")
            .option("numRows", 5).option("truncate", False), once).start()
run(q, once, int(sys.argv[sys.argv.index("--seconds") + 1]) if "--seconds" in sys.argv else None)
