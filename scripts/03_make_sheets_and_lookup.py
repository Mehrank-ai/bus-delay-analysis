"""Make the two Google Sheets files (step 1.6, option B) and the borough table."""
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "src"))
from config import SEED  # noqa: E402

lookup = pd.DataFrame([
    # approximate centre points, entered by hand for the map
    ("Bronx", 40.8448, -73.8648, "NYC borough"),
    ("Brooklyn", 40.6782, -73.9442, "NYC borough"),
    ("Manhattan", 40.7831, -73.9712, "NYC borough"),
    ("Queens", 40.7282, -73.7949, "NYC borough"),
    ("Staten Island", 40.5795, -74.1502, "NYC borough"),
    ("Nassau County", 40.6546, -73.5594, "Outside NYC"),
    ("Westchester", 41.1220, -73.7949, "Outside NYC"),
    ("Rockland County", 41.1489, -73.9830, "Outside NYC"),
    ("Suffolk", 40.9849, -72.6151, "Outside NYC"),
    ("Upstate", 42.6526, -73.7562, "Outside NYC"),
    ("New Jersey", 40.0583, -74.4057, "Outside NYC"),
    ("Connecticut", 41.6032, -73.0877, "Outside NYC"),
], columns=["boro_name", "latitude", "longitude", "area_type"])
(ROOT / "data" / "lookup").mkdir(parents=True, exist_ok=True)
lookup.to_excel(ROOT / "data" / "lookup" / "borough_lookup.xlsx", index=False)

df = pd.read_csv(ROOT / "data" / "processed" / "bus_main.csv", dtype=str)
keep = ["busbreakdown_id", "occurred_on", "run_type", "reason", "boro",
        "bus_company_name", "how_long_delayed", "number_of_students_on_the_bus",
        "schools_serviced"]
for year in ["2023-2024", "2024-2025"]:
    part = df[(df["school_year"] == year) & df["schools_serviced"].fillna("").str.contains(",")]
    part = part[keep].sample(min(500, len(part)), random_state=SEED)
    name = ROOT / "data" / "processed" / f"sheet_{year.replace('-', '_')}.csv"
    part.to_csv(name, index=False)
    print(name.name, len(part), "rows; schools_serviced holds comma-separated values")
print("Saved borough_lookup.xlsx with", len(lookup), "rows")
