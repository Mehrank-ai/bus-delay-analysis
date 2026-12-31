"""Project settings. Every notebook reads them."""
import datetime
import getpass
import os

USERNAME = os.environ.get("BUS_USER") or getpass.getuser()   # your Ubuntu username, found automatically
PART_CODE = "mehran12"               # the code your instructor gave you

# HDFS folder of the project. BUS_BASE lets you test on local files instead.
BASE = os.environ.get("BUS_BASE", f"hdfs://localhost:9000/user/{USERNAME}/busdelay")

SEED = 7
SCHOOL_YEARS = ["2022-2023", "2023-2024", "2024-2025", "2025-2026"]
TEST_YEAR = "2025-2026"      # models train on the earlier years
LONG_DELAY_OVER = 30         # long delay = more than 30 minutes
MORE_THAN_90 = 105.0         # assumption: minutes used for "more than 90"
MAX_STUDENTS = 100           # a larger count on one bus is treated as a typing error


def stamp(step):
    """Print who ran the step and when, so it shows in the screenshot."""
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"Step {step} | {USERNAME} | {PART_CODE} | {now}")
