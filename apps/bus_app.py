"""Step 4.8. Gradio app for one classification model.

Usage: python apps/bus_app.py logistic        (port 7860)
       python apps/bus_app.py random_forest   (port 7861)
"""
import csv
import datetime
import pathlib
import sys
import traceback

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "src"))
from pyspark.ml import PipelineModel  # noqa: E402
from pyspark.sql import functions as F  # noqa: E402

from config import BASE, PART_CODE, USERNAME  # noqa: E402
from features import CATEGORIES, KEYS, NUMBERS  # noqa: E402
from session import get_spark  # noqa: E402

NAME = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("logistic", "random_forest") else "logistic"
LOG = ROOT / "data" / "processed" / f"app_log_{NAME}.csv"
spark = get_spark(f"busdelay-app-{NAME}-{USERNAME}")
model = PipelineModel.load(f"{BASE}/models/{NAME}")
clean = spark.read.parquet(f"{BASE}/clean/bus_clean")


def values(col):
    return sorted(r[0] for r in clean.select(col).distinct().collect() if r[0])


LATEST = {}   # newest 30 and 90 day history for each company, borough and run type
for p, key in KEYS.items():
    t = spark.read.parquet(f"{BASE}/features/hist_{p}")
    cols = [f"{p}_{m}{k}" for m in ("avg", "n") for k in (30, 90)]
    rows = t.groupBy(key).agg(F.max_by(F.struct(*cols), "date").alias("v")).collect()
    LATEST[p] = {r[0]: r["v"].asDict() for r in rows}


def predict(company, boro, run, reason, hour, weekday, month, rain, snow, tmax, tmin):
    row = [datetime.datetime.now().isoformat(timespec="seconds"), company, boro, run, reason, hour, weekday, month, rain, snow, tmax, tmin]
    result = ""
    try:
        if not all([company, boro, run, reason, weekday, month]):
            raise ValueError("Please choose a value in every list.")
        if hour is None or not 0 <= float(hour) <= 23:
            raise ValueError("Hour must be between 0 and 23.")
        if min(float(rain), float(snow)) < 0:
            raise ValueError("Rain and snow cannot be negative.")
        if float(tmin) > float(tmax):
            raise ValueError("The lowest temperature is above the highest.")
        x = {"run_type": run, "boro_clean": boro, "reason_clean": reason, "weekday": str(DAYS.index(weekday) + 1),
             "month": str(int(month)), "hour": float(hour), "rain_mm": float(rain), "snow_mm": float(snow),
             "tmax_c": float(tmax), "tmin_c": float(tmin)}
        for p, k in (("company", company), ("boro", boro), ("run", run)):
            for name, v in LATEST[p][k].items():
                x[name] = 40.0 if v is None else float(v)
        out = model.transform(spark.createDataFrame([x]).select(CATEGORIES + NUMBERS)).first()
        chance = out["probability"][1]
        result = f"{'LONG delay (over 30 minutes)' if out['prediction'] == 1 else 'Short delay (30 minutes or less)'}\nChance of a long delay: {chance:.0%}"
    except Exception as err:
        result = f"Error: {err}\n\n{traceback.format_exc()}"
    LOG.parent.mkdir(parents=True, exist_ok=True)
    first = not LOG.exists()
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if first:
            w.writerow(["time", "company", "boro", "run_type", "reason", "hour", "weekday", "month", "rain", "snow", "tmax", "tmin", "result"])
        w.writerow(row + [result.splitlines()[0]])
    return result


DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
if __name__ == "__main__":
    import gradio as gr
    companies = sorted(LATEST["company"])
    gr.Interface(
        predict,
        [gr.Dropdown(companies, label="Bus company"), gr.Dropdown(values("boro_clean"), label="Borough or area"),
         gr.Dropdown(sorted(LATEST["run"]), label="Run type"), gr.Dropdown(values("reason_clean"), label="Reason"),
         gr.Number(7, label="Hour (0 to 23)"), gr.Dropdown(DAYS, value="Monday", label="Weekday"),
         gr.Dropdown([str(i) for i in range(1, 13)], value="10", label="Month"),
         gr.Number(0, label="Rain (mm)"), gr.Number(0, label="Snow (mm)"),
         gr.Number(18, label="Highest temperature (C)"), gr.Number(10, label="Lowest temperature (C)")],
        gr.Textbox(label="Result", lines=6),
        title=f"School bus delay: {NAME.replace('_', ' ')}",
        description="Predicts whether a reported running-late incident will last more than 30 minutes. "
                    f"Step 4.8 | {USERNAME} | {PART_CODE} | app started {datetime.datetime.now():%Y-%m-%d %H:%M}",
        flagging_mode="never",
    ).launch(server_port=7860 if NAME == "logistic" else 7861)
