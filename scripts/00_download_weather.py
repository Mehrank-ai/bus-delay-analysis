"""Download daily New York weather from NOAA (Central Park station)."""
import io
import pathlib

import pandas as pd
import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
r = requests.get("https://www.ncei.noaa.gov/access/services/data/v1", timeout=120, params={
    "dataset": "daily-summaries", "stations": "USW00094728",
    "startDate": "2022-07-01", "endDate": "2026-06-30",
    "dataTypes": "PRCP,SNOW,TMAX,TMIN", "units": "metric", "format": "csv"})
r.raise_for_status()
out = ROOT / "data" / "raw" / "weather_raw.csv"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(r.content)
print("Saved", out, len(pd.read_csv(io.BytesIO(r.content))), "days")
