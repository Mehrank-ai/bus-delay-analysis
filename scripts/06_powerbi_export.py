"""Make the files that Power BI loads. Run it after the Part 4 notebook."""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "src"))
from pyspark.sql import functions as F  # noqa: E402

from config import BASE  # noqa: E402
from features import with_calendar  # noqa: E402
from session import get_spark  # noqa: E402

OUT = ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)
spark = get_spark("busdelay-powerbi")
b = with_calendar(spark.read.parquet(f"{BASE}/clean/bus_clean"))
p = spark.read.parquet(f"{BASE}/out/predictions").select("busbreakdown_id", "predicted_minutes")
d = (b.join(p, "busbreakdown_id", "left")
      .select("busbreakdown_id", "date", F.hour("occurred_on").alias("hour"), "school_year", "company_clean", "boro_clean",
              "run_type", "reason_clean", "breakdown_or_running_late", "has_contractor_notified_parents", "delay_minutes",
              "number_of_students_on_the_bus", "students_clean", "sim_funding_per_student", "sim_cost_per_student",
              "sim_rating", "predicted_minutes").toPandas().sort_values(["date", "busbreakdown_id"]))


def dim(col, name):
    v = pd.DataFrame({name: sorted(d[col].unique())})
    v.insert(0, f"{name}_id", range(1, len(v) + 1))
    d[f"{name}_id"] = d[col].map(dict(zip(v[name], v[f"{name}_id"])))
    return v


company, area, run, reason = dim("company_clean", "company"), dim("boro_clean", "area"), dim("run_type", "run"), dim("reason_clean", "reason")
look = pd.read_excel(ROOT / "data/lookup/borough_lookup.xlsx").rename(columns={"boro_name": "area"})
area = area.merge(look, on="area", how="left").fillna({"area_type": "Unknown"})
fact = pd.DataFrame({
    "incident_id": d["busbreakdown_id"], "date": d["date"], "hour": d["hour"], "company_id": d["company_id"], "area_id": d["area_id"],
    "run_id": d["run_id"], "reason_id": d["reason_id"], "is_breakdown": (d["breakdown_or_running_late"] == "Breakdown").astype(int),
    "parents_notified": (d["has_contractor_notified_parents"] == "Yes").astype(int), "delay_minutes": d["delay_minutes"],
    "students": d["students_clean"].astype("Int64"),
    "student_count_type": np.where(d["number_of_students_on_the_bus"].isna(), "Missing", np.where(d["students_clean"].isna(), "Impossible", np.where(d["students_clean"] == 0, "Zero recorded", "Usable"))),
    "sim_funding": d["sim_funding_per_student"], "sim_cost": d["sim_cost_per_student"], "sim_rating": d["sim_rating"],
    "predicted_minutes": d["predicted_minutes"].round(1)})
fact.to_csv(OUT / "incidents.csv", index=False)
company.to_csv(OUT / "companies.csv", index=False)
run.to_csv(OUT / "run_types.csv", index=False)
reason.to_csv(OUT / "reasons.csv", index=False)
area.to_excel(OUT / "areas.xlsx", index=False)                                     # Excel source
w = pd.read_csv(ROOT / "data/processed/weather.csv")
w["weather"] = np.where(w["snow_mm"] > 0, "Snow", np.where(w["rain_mm"] >= 1, "Rain", "Dry"))
w.to_json(OUT / "weather.json", orient="records", indent=0)                        # JSON source
s = pd.read_csv(ROOT / "data/processed/scorecard.csv").merge(company, left_on="company_clean", right_on="company")
s = s.merge(pd.read_csv(ROOT / "data/processed/reporting_habits.csv")[["company_clean", "most_used_range", "percent_of_reports"]], on="company_clean", how="left")
s[["company_id", "company", "incidents", "actual", "expected", "adjusted_gap", "margin", "most_used_range", "percent_of_reports"]].to_csv(OUT / "scorecard.csv", index=False)
for f in sorted(OUT.iterdir()):
    print(f.name, round(f.stat().st_size / 1e6, 2), "MB")
print(len(fact), "incidents")
