"""Step 6.1. Data quality rules. Each rule marks the rows that BREAK it."""
from pyspark.sql import functions as F
from pyspark.sql.window import Window

BOROS = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island", "Nassau County", "Westchester",
         "New Jersey", "Connecticut", "Rockland County", "Suffolk", "Upstate", "All Boroughs", "Nassau"]
RANGES = ["0-15 Min", "16-30 Min", "31-45 Min", "46-60 Min", "61-90 Min"]


def rules():
    c = F.col
    year_start = F.to_date(F.concat(F.substring("school_year", 1, 4), F.lit("-07-01")))
    return [
        ("R01", "missing", "No date", c("occurred_on").isNull()),
        ("R02", "missing", "No borough", c("boro").isNull()),
        ("R03", "missing", "No run type", c("run_type").isNull()),
        ("R04", "missing", "Running late but no delay time", (c("breakdown_or_running_late") == "Running Late") & c("how_long_delayed").isNull()),
        ("R05", "duplicate", "ID used more than once", F.count("*").over(Window.partitionBy("busbreakdown_id")) > 1),
        ("R06", "invalid", "Student count below 0 or over 100", (c("number_of_students_on_the_bus") < 0) | (c("number_of_students_on_the_bus") > 100)),
        ("R07", "invalid", "Borough not in the allowed list", ~c("boro").isin(BOROS)),
        ("R08", "invalid", "Delay text not in the allowed list", ~c("how_long_delayed").isin(RANGES)),
        ("R09", "inconsistent", "Record created before the incident", c("created_on") < c("occurred_on")),
        ("R10", "inconsistent", "Date outside its school year", (F.to_date("occurred_on") < year_start) | (F.to_date("occurred_on") >= F.add_months(year_start, 12))),
        ("R11", "inconsistent", "Pre-K flag does not match run type", (c("run_type") == "Pre-K/EI") != (c("school_age_or_prek") == "Pre-K")),
        ("R12", "out of date", "Reported more than 1 day after the incident", F.datediff("created_on", "occurred_on") > 1),
        ("R13", "out of date", "Last update is the 1900 placeholder", F.year("last_updated_on") <= 1900),
    ]


def check(df):
    flagged = df.select("busbreakdown_id", *[F.coalesce(cond, F.lit(False)).cast("int").alias(code) for code, _, _, cond in rules()])
    totals = flagged.agg(*[F.sum(code).alias(code) for code, *_ in rules()]).first()
    return flagged, [(code, kind, text, totals[code]) for code, kind, text, _ in rules()]
