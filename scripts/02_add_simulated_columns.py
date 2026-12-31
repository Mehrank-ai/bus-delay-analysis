"""Add the columns the public dataset does not have. Every one starts with sim_.

Seed 7 makes the result the same on every run.
Run from the repository folder:  python scripts/02_add_simulated_columns.py
"""
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "src"))
from cleaning import clean_boro, delay_minutes  # noqa: E402
from config import SEED  # noqa: E402

raw = ROOT / "data" / "raw" / "bus_delays_raw.csv"
out = ROOT / "data" / "processed" / "bus_main.csv"
out.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(raw, dtype=str)
df.columns = [c.strip().lower() for c in df.columns]
for c in ["occurred_on", "created_on", "informed_on", "last_updated_on"]:
    df[c] = pd.to_datetime(df[c], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")
df = df.sort_values(["occurred_on", "busbreakdown_id"], kind="stable").reset_index(drop=True)

rng = np.random.default_rng(SEED)
n = len(df)

# Dollars per student per trip. The base values are invented for this project.
special = df["run_type"].fillna("").str.contains("Special Ed").to_numpy()
funding = np.where(special, 32.0, 14.0) + rng.normal(0, 2.0, n)
outside = ~df["boro"].map(clean_boro).isin(
    ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"]).to_numpy()
cost = np.where(special, 26.0, 11.0) + np.where(outside, 4.0, 0.0) + rng.normal(0, 2.5, n)
df["sim_funding_per_student"] = funding.clip(1).round(2)
df["sim_cost_per_student"] = cost.clip(1).round(2)
df["sim_channel"] = rng.choice(["Phone", "App", "Email"], size=n, p=[0.5, 0.35, 0.15])

COMMENTS = {
    "good": ["Thanks for the quick update, the driver was very helpful.",
             "Only a short wait today, good service.",
             "Happy that the bus still reached school on time."],
    "mixed": ["The bus was late but the driver was polite.",
              "Another delay today, please send updates earlier.",
              "We waited at the stop and got one message."],
    "bad": ["Terrible delay, my child missed the first class.",
            "Very bad service, nobody told us the bus was late.",
            "This is the worst wait we have had, I am angry."],
}
minutes = df["how_long_delayed"].map(delay_minutes).astype(float).fillna(30).to_numpy()
mood = np.where(minutes <= 20, "good", np.where(minutes <= 45, "mixed", "bad"))
# 20% of comments get a random mood, so text does not simply repeat the delay.
swap = rng.random(n) < 0.20
mood = np.where(swap, rng.choice(["good", "mixed", "bad"], size=n), mood)
pick = rng.integers(0, 3, n)
df["sim_parent_comment"] = [COMMENTS[m][i] for m, i in zip(mood, pick)]

low = {"good": 4, "mixed": 3, "bad": 1}
df["sim_rating"] = np.array([low[m] for m in mood]) + np.where(mood == "mixed", 0, rng.integers(0, 2, n))

df.to_csv(out, index=False)
print(f"Saved {out} with {n:,} rows and {df.shape[1]} columns")
print("Simulated columns:", [c for c in df.columns if c.startswith("sim_")])
