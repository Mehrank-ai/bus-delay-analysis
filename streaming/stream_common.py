import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "src"))
import pandas as pd  # noqa: E402
from pyspark.sql import functions as F  # noqa: E402
from pyspark.sql.types import (DoubleType, StringType, StructField, StructType,  # noqa: E402
                               TimestampType)

import cleaning as cl  # noqa: E402
from config import BASE, MAX_STUDENTS, USERNAME, stamp  # noqa: E402,F401
from session import get_spark  # noqa: E402

TYPES = {"occurred_on": TimestampType(), "number_of_students_on_the_bus": DoubleType()}


def schema():
    """Explicit schema: a stream is not allowed to guess its column types."""
    cols = pd.read_csv(ROOT / "data/processed/bus_main.csv", nrows=0).columns
    return StructType([StructField(c, TYPES.get(c, StringType()), True) for c in cols])


def read_stream(spark, per_trigger=1):
    return (spark.readStream.schema(schema()).option("header", True).option("quote", '"').option("escape", '"')
            .option("maxFilesPerTrigger", per_trigger).csv(f"{BASE}/stream_in"))


def run(query, once, seconds=None):
    """--once reads what is there and stops. Without it the query runs until Ctrl+C, or for the given seconds."""
    try:
        if seconds is None:
            query.awaitTermination()
        elif not query.awaitTermination(seconds):
            query.stop()
    except KeyboardInterrupt:
        query.stop()
    if query.exception():
        raise query.exception()


def trigger(writer, once):
    return writer.trigger(availableNow=True) if once else writer.trigger(processingTime="5 seconds")
