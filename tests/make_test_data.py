"""FAKE data in the same shape as the real file, only for testing the code.

Never use its output in the report. It refuses to overwrite a downloaded file.
"""
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
out = ROOT / "data" / "raw" / "bus_delays_raw.csv"
if out.exists() and "--force" not in sys.argv:
    sys.exit(f"{out} exists already; not overwriting it.")
out.parent.mkdir(parents=True, exist_ok=True)
r = np.random.default_rng(1)
n = 20000
start = r.choice([2022, 2023, 2024, 2025], n)
day = r.integers(0, 290, n)
t = (pd.to_datetime(pd.Series(start).astype(str) + "-09-05")
     + pd.to_timedelta(day, "D") + pd.to_timedelta(r.integers(330, 960, n), "min"))
iso = t.dt.strftime("%Y-%m-%dT%H:%M:%S.000")
df = pd.DataFrame({
    "school_year": [f"{y}-{y+1}" for y in start],
    "busbreakdown_id": 1800000 + np.arange(n),
    "run_type": r.choice(["Special Ed AM Run", "Special Ed PM Run", "General Ed AM Run", "Pre-K/EI", None], n, p=[.6, .15, .15, .09, .01]),
    "bus_no": r.integers(100, 9999, n), "route_number": [f"Q{x:03d}" for x in r.integers(1, 400, n)],
    "reason": r.choice(["Heavy Traffic", "Other", "Mechanical Problem", "Won`t Start", "Won't Start", "Late Return from Field Trip", "Late return from Field Trip", None], n, p=[.55, .12, .1, .05, .03, .03, .02, .1]),
    "schools_serviced": [",".join(map(str, r.integers(10000, 29999, r.integers(1, 5)))) for _ in range(n)],
    "occurred_on": iso, "created_on": iso,
    "boro": r.choice(["Brooklyn", "Bronx", "Manhattan", "Queens", "Staten Island", "Nassau County", "Nassau", "All Boroughs", "Westchester", None], n, p=[.25, .22, .18, .18, .05, .04, .02, .01, .03, .02]),
    "bus_company_name": r.choice(["G.V.C., LTD.", "G.V.C. LTD. (B2192)", "PRIDE TRANSPORTATION (SCH AGE)", "PIONEER TRANSPORTATION CORP", "L & M BUS CORP (A)", "L & M BUS CORP."], n),
    "how_long_delayed": r.choice(["0-15 Min", "16-30 Min", "31-45 Min", "46-60 Min", "61-90 Min", "61-90Min", "Morethan90", "Upto15Min", "30 MINS.", None], n, p=[.1, .3, .18, .1, .17, .03, .02, .02, .02, .06]),
    "number_of_students_on_the_bus": r.choice([0, 1, 2, 5, 12, 6103], n, p=[.67, .1, .1, .08, .0498, .0002]),
    "has_contractor_notified_schools": r.choice(["Yes", "No"], n), "has_contractor_notified_parents": r.choice(["Yes", "No"], n),
    "have_you_alerted_opt": r.choice(["Yes", "No"], n), "informed_on": iso, "incident_number": None,
    "last_updated_on": "1900-01-01T00:00:00.000",
    "breakdown_or_running_late": r.choice(["Running Late", "Breakdown"], n, p=[.88, .12]),
    "school_age_or_prek": r.choice(["School-Age", "Pre-K"], n, p=[.92, .08])})
df = pd.concat([df, df.iloc[:15]])
df.to_csv(out, index=False)
print("FAKE test file:", out, len(df))
