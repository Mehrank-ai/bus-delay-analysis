"""Cleaning rules, written once for pandas and once for PySpark.

Both versions follow the same rules so their results can be compared
(live challenge for Part 1).
"""
import re

import pandas as pd
from pyspark.sql import functions as F

from config import LONG_DELAY_OVER, MAX_STUDENTS, MORE_THAN_90

RANGE = r"(\d{1,3})\s*-\s*(\d{1,3})"
MORE = r"more\s*than\s*(\d{1,3})"
UPTO = r"up\s*to\s*(\d{1,3})"
HOUR = r"(\d{1,2})\s*h(?:ou)?rs?\b\D*(\d{1,2})?"
SINGLE = r"^\D*(\d{1,3})\D*$"

BORO_FIX = {"nassau": "Nassau County", "all boroughs": "Unknown", "": "Unknown"}
REASON_FIX = {
    "won`t start": "Won't Start",
    "won't start": "Won't Start",
    "late return from field trip": "Late return from Field Trip",
    "": "Unknown",
}

# Remove a bracket and what follows (some are cut off), punctuation, then endings such as INC.
COMPANY_RULES = [
    (r"\(.*$", " "), (r",", " "), (r"[.`']", ""), (r"\s+", " "),
    (r"( (INC|CORP|COR|LTD|LLC|CO))+ ?$", ""),
]
COMPANY_FIX = {
    "PHILLIP BUS": "PHILLIP BUS SERVICE", "PHILLIPS BUS SERVICE": "PHILLIP BUS SERVICE",
    "PHILLIPBUSSERVICE": "PHILLIP BUS SERVICE", "PHILLIPSBUSSERVICE": "PHILLIP BUS SERVICE",
    "CAREFUL BUS SERVICE": "CAREFUL BUS",
}


# ---------- pandas ----------
def delay_minutes(text):
    """'16-30 Min' -> 23.0, '30 MINS.' -> 30.0, 'Morethan90' -> 105.0, blank -> None."""
    if text is None or pd.isna(text):
        return None
    t = str(text).lower().strip()
    m = re.search(RANGE, t)
    if m:
        return (int(m[1]) + int(m[2])) / 2
    if re.search(MORE, t):
        return MORE_THAN_90
    m = re.search(UPTO, t)
    if m:
        return int(m[1]) / 2
    m = re.search(HOUR, t)
    if m:
        return float(int(m[1]) * 60 + int(m[2] or 0))
    m = re.search(SINGLE, t)
    return float(m[1]) if m else None


def _tidy(text):
    return "" if text is None or pd.isna(text) else re.sub(r"\s+", " ", str(text)).strip()


def clean_boro(text):
    t = _tidy(text)
    return BORO_FIX.get(t.lower(), t)


def clean_reason(text):
    t = _tidy(text)
    return REASON_FIX.get(t.lower(), t)


def clean_company(text):
    """'G.V.C. LTD. (B2192)' and 'G.V.C., LTD.' both become 'GVC'."""
    t = _tidy(text).upper()
    for pattern, new in COMPANY_RULES:
        t = re.sub(pattern, new, t)
    t = t.strip()
    return COMPANY_FIX.get(t, t) or "UNKNOWN"


def clean_pandas(df):
    out = df.drop_duplicates(subset=["busbreakdown_id"]).copy()
    out["boro_clean"] = out["boro"].map(clean_boro)
    out["reason_clean"] = out["reason"].map(clean_reason)
    out["company_clean"] = out["bus_company_name"].map(clean_company)
    out["delay_minutes"] = out["how_long_delayed"].map(delay_minutes).astype("float64")
    out["is_long_delay"] = (out["delay_minutes"] > LONG_DELAY_OVER).astype("float64")
    out.loc[out["delay_minutes"].isna(), "is_long_delay"] = float("nan")
    s = pd.to_numeric(out["number_of_students_on_the_bus"], errors="coerce")
    out["students_clean"] = s.where((s >= 0) & (s <= MAX_STUDENTS))
    return out


# ---------- PySpark (built-in functions only, no UDF) ----------
def _tidy_col(c):
    return F.trim(F.regexp_replace(F.coalesce(F.col(c), F.lit("")), r"\s+", " "))


def _fix(col, mapping):
    result = None
    for bad, good in mapping.items():
        cond = F.lower(col) == bad
        result = F.when(cond, good) if result is None else result.when(cond, good)
    return result.otherwise(col)


def delay_minutes_col(c):
    t = F.lower(F.trim(F.col(c)))

    def num(pattern, group):
        return F.regexp_extract(t, pattern, group).cast("double")

    return (
        F.when(t.rlike(RANGE), (num(RANGE, 1) + num(RANGE, 2)) / 2)
        .when(t.rlike(MORE), F.lit(MORE_THAN_90))
        .when(t.rlike(UPTO), num(UPTO, 1) / 2)
        .when(t.rlike(HOUR), num(HOUR, 1) * 60 + F.coalesce(num(HOUR, 2), F.lit(0.0)))
        .when(t.rlike(SINGLE), num(SINGLE, 1))
    )


def clean_spark(df):
    company = F.upper(_tidy_col("bus_company_name"))
    for pattern, new in COMPANY_RULES:
        company = F.regexp_replace(company, pattern, new)
    company = F.trim(company)
    company = F.coalesce(*[F.when(company == k, v) for k, v in COMPANY_FIX.items()], company)
    s = F.col("number_of_students_on_the_bus").cast("double")
    return (
        df.dropDuplicates(["busbreakdown_id"])
        .withColumn("boro_clean", _fix(_tidy_col("boro"), BORO_FIX))
        .withColumn("reason_clean", _fix(_tidy_col("reason"), REASON_FIX))
        .withColumn("company_clean", F.when(company == "", "UNKNOWN").otherwise(company))
        .withColumn("delay_minutes", delay_minutes_col("how_long_delayed"))
        .withColumn("is_long_delay", (F.col("delay_minutes") > LONG_DELAY_OVER).cast("double"))
        .withColumn("students_clean", F.when((s >= 0) & (s <= MAX_STUDENTS), s))
    )
