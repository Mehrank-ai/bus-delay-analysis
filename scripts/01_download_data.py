"""Download four school years of the real dataset from NYC Open Data.

Run from the repository folder:  python scripts/01_download_data.py
"""
import pathlib
import sys

import requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "src"))
from config import SCHOOL_YEARS  # noqa: E402

URL = "https://data.cityofnewyork.us/resource/ez4e-fazm.csv"
PAGE = 50000
out = ROOT / "data" / "raw" / "bus_delays_raw.csv"
out.parent.mkdir(parents=True, exist_ok=True)
tmp = out.with_suffix(".part")

with open(tmp, "wb") as f:
    first = True
    for year in SCHOOL_YEARS:
        offset = 0
        while True:
            r = requests.get(URL, timeout=180, params={
                "$where": f"school_year='{year}'", "$order": ":id",
                "$limit": PAGE, "$offset": offset})
            r.raise_for_status()
            header, _, body = r.content.partition(b"\n")
            if first:
                f.write(header + b"\n")
                first = False
            if not body.strip():
                break
            f.write(body if body.endswith(b"\n") else body + b"\n")
            offset += PAGE
            print(f"{year}: up to {offset:,} rows requested")
tmp.replace(out)
print("Saved", out, f"{out.stat().st_size / 1e6:.0f} MB")
