"""Find the scheduled hours with the largest departure delay burden."""

import sqlite3
import sys
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent
url = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/nycflights13/flights.csv"
data = pd.read_csv(
    sys.argv[1] if len(sys.argv) > 1 else url, usecols=["origin", "hour", "dep_delay"]
)
assert len(data) == 336776 and data.dep_delay.isna().sum() == 8255
with sqlite3.connect(":memory:") as db:
    # Keep the original rows for a second check in pandas.
    data.to_sql("flights", db, index=False)
    report = pd.read_sql_query((root / "windows.sql").read_text(), db)

# Check each group against the original rows.
for r in report.itertuples():
    subset = data[(data.origin == r.origin) & (data.hour == r.hour)].dep_delay
    assert len(subset) == r.scheduled and subset.count() == r.observed
    assert subset.clip(lower=0).sum() == r.delay_minutes
    assert (subset >= 15).sum() == r.late
assert report.priority.eq(1).sum() == 3
report.to_csv(root / "windows.csv", index=False)
print(report[report.priority == 1].to_string(index=False))
print("Rows outside the volume cutoff:", len(data) - report.scheduled.sum())
