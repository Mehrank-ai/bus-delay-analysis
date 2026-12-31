"""Tidy the NOAA file into data/processed/weather.csv."""
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
w = pd.read_csv(ROOT / "data" / "raw" / "weather_raw.csv")
w.columns = [c.strip().upper() for c in w.columns]
for c in ["PRCP", "SNOW", "TMAX", "TMIN"]:
    w[c] = pd.to_numeric(w[c], errors="coerce")
w = w.rename(columns={"DATE": "date", "PRCP": "rain_mm", "SNOW": "snow_mm",
                      "TMAX": "tmax_c", "TMIN": "tmin_c"})
w = w[["date", "rain_mm", "snow_mm", "tmax_c", "tmin_c"]].drop_duplicates("date").sort_values("date")
print("Missing before filling:\n", w.isna().sum().to_string())
w[["rain_mm", "snow_mm"]] = w[["rain_mm", "snow_mm"]].fillna(0)
w[["tmax_c", "tmin_c"]] = w[["tmax_c", "tmin_c"]].interpolate(limit_direction="both")
w.to_csv(ROOT / "data" / "processed" / "weather.csv", index=False)
print("Saved weather.csv:", len(w), "days", w["date"].min(), "to", w["date"].max())
