# School Bus Delay Analysis

Mehran Zaman, BSDS-A, 7th semester, roll number 20. Big Data Analytics project, Institute of Management Sciences, Peshawar.

This project finds which areas, companies and causes have the longest reported school bus delays in New York City, and predicts how long a delay will last.

## Submission items

| Item | Where |
|---|---|
| Notebooks | [`notebooks/`](notebooks) |
| Python scripts | [`scripts/`](scripts), [`src/`](src), [`apps/`](apps) |
| Streaming code | [`streaming/`](streaming) |
| Data quality code | [`quality/rules.py`](quality/rules.py), [`quality/access_test.sh`](quality/access_test.sh), [`notebooks/part6_quality_privacy.ipynb`](notebooks/part6_quality_privacy.ipynb) |
| SQL for BigQuery | [`sql/bus_queries.sql`](sql/bus_queries.sql) (own data), [`sql/taxi_queries.sql`](sql/taxi_queries.sql) (public taxi data) |
| Data dictionary | [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md) |

## Notebooks

| Notebook | Part |
|---|---|
| `part1_eda_pyspark.ipynb` | 1. First analysis in pandas and PySpark |
| `part2_sql_case_study.ipynb` | 2. Spark SQL, windows, joins and text |
| `part3_bigquery_etl.ipynb` | 3. BigQuery and ETL |
| `part4_machine_learning.ipynb` | 4. Regression and classification |
| `part6_quality_privacy.ipynb` | 6. Data quality and privacy |

Part 5 (streaming) is in `streaming/`, numbered in the order the scripts run.

## Data

[Bus Breakdown and Delays](https://data.cityofnewyork.us/d/ez4e-fazm), NYC Open Data, school years 2022-2023 to 2025-2026, 353,878 incidents. Weather comes from NOAA. The data holds reported incidents only, so this project does not claim a delay rate per trip. Columns starting with `sim_` are simulated.

The data files are large, so they are not stored here. The scripts below download them.

## Run it

Tested on Ubuntu 22.04 with Java 11, Hadoop 3.4.2 and the packages in `requirements.txt`. Start HDFS, then run from this folder:

```bash
python scripts/00_download_weather.py
python scripts/01_download_data.py
python scripts/02_add_simulated_columns.py
python scripts/02b_prepare_weather.py
python scripts/03_make_sheets_and_lookup.py
bash scripts/04_hdfs_part1.sh
jupyter notebook
```

For BigQuery, set `BUS_KEY` (path to the service account key) and `BUS_PROJECT` before starting Jupyter. Keys are never stored in this repository.
