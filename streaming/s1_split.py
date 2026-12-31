"""Step 5.1a. Sort the test year by date and split it into 24 CSV files.

Run every script from the repository folder, for example: python streaming/s1_split.py
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "src"))
from config import TEST_YEAR, stamp  # noqa: E402
import pandas as pd  # noqa: E402

stamp("5.1 split")
N = 24
df = pd.read_csv(ROOT / "data/processed/bus_main.csv", dtype=str)
df = df[df["school_year"] == TEST_YEAR].sort_values(["occurred_on", "busbreakdown_id"]).reset_index(drop=True)
out = ROOT / "data/processed/stream_parts"
out.mkdir(parents=True, exist_ok=True)
size = -(-len(df) // N)
for i in range(N):
    df.iloc[i * size:(i + 1) * size].to_csv(out / f"part_{i + 1:02d}.csv", index=False)
print(N, "files,", len(df), "rows in", out)
