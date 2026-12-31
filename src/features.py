"""Features shared by the models, the streaming job and the Power BI export."""
from pyspark.sql import functions as F
from pyspark.sql.window import Window

KEYS = {"company": "company_clean", "boro": "boro_clean", "run": "run_type"}


def with_calendar(df):
    return (df.withColumn("date", F.to_date("occurred_on"))
              .withColumn("hour", F.hour("occurred_on").cast("double"))
              .withColumn("weekday", F.dayofweek("occurred_on").cast("string"))
              .withColumn("month", F.month("occurred_on").cast("string"))
              .withColumn("run_type", F.coalesce("run_type", F.lit("Unknown")))
              .withColumn("student_minutes", F.when(
                  F.col("students_clean") >= 1, F.col("delay_minutes") * F.col("students_clean"))))


def history_table(df, prefix):
    """Average delay and incidents per key over the previous 30 and 90 days.

    rangeBetween(-30, -1) stops at yesterday, so a row never sees its own day.
    """
    key = KEYS[prefix]
    daily = (df.filter(F.col("delay_minutes").isNotNull())
               .groupBy(key, "date").agg(F.sum("delay_minutes").alias("s"), F.count("*").alias("n")))
    days = df.select(key, "date").distinct()
    daily = days.join(daily, [key, "date"], "left").fillna({"s": 0.0, "n": 0})
    daily = daily.withColumn("d", F.datediff("date", F.lit("2000-01-01")))
    for k in (30, 90):
        w = Window.partitionBy(key).orderBy("d").rangeBetween(-k, -1)
        n = F.sum("n").over(w)
        daily = (daily.withColumn(f"{prefix}_n{k}", F.coalesce(n, F.lit(0)).cast("double"))
                      .withColumn(f"{prefix}_avg{k}", F.when(n > 0, F.sum("s").over(w) / n)))
    return daily.drop("s", "n", "d")


def history_tables(df):
    return {p: history_table(df, p) for p in KEYS}


def add_features(df, weather, hist, default_avg):
    """Works on a normal DataFrame and on a stream (stream-static joins)."""
    out = with_calendar(df).join(F.broadcast(weather), "date", "left")
    for p, key in KEYS.items():
        out = out.join(F.broadcast(hist[p]), [key, "date"], "left")
    avgs = [f"{p}_avg{k}" for p in KEYS for k in (30, 90)]
    counts = [f"{p}_n{k}" for p in KEYS for k in (30, 90)]
    return (out.fillna(default_avg, subset=avgs).fillna(0.0, subset=counts)
               .fillna(0.0, subset=["rain_mm", "snow_mm"]).fillna(12.0, subset=["tmax_c", "tmin_c"]))


# breakdown_or_running_late is left out: breakdown records never have a delay time.
CATEGORIES = ["run_type", "boro_clean", "reason_clean", "weekday", "month"]
NUMBERS = (["hour", "rain_mm", "snow_mm", "tmax_c", "tmin_c"]
           + [f"{p}_{m}{k}" for p in KEYS for m in ("avg", "n") for k in (30, 90)])
