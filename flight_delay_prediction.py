"""Evaluate departure delay estimates for New York flights."""

from pathlib import Path
import sys
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

source = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/nycflights13/flights.csv"
columns = ["month", "day", "hour", "carrier", "origin", "distance", "dep_delay"]
data = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else source, usecols=columns)
# A missing delay doesn't mean an on-time flight.
print("Missing delays:", data.dep_delay.isna().sum())
data = data.dropna(subset=columns).copy()
data["weekday"] = pd.to_datetime(
    dict(year=2013, month=data.month, day=data.day)
).dt.weekday
# Save the last quarter for testing.
train = data[data.month <= 9]
test = data[data.month > 9].copy()


def inputs(frame):
    return pd.get_dummies(
        frame[["origin", "carrier", "hour", "weekday", "distance"]], dtype=int
    )


x = inputs(train)
# Keep the same route and airline columns in both sets.
x_test = inputs(test).reindex(columns=x.columns, fill_value=0)
model = RandomForestRegressor(
    n_estimators=40, max_depth=10, min_samples_leaf=80, random_state=42
)
model.fit(x, train.dep_delay)
test["estimate"] = model.predict(x_test)
# Use each airport's training median as a reference.
test["baseline"] = test.origin.map(train.groupby("origin").dep_delay.median())
for name in ["estimate", "baseline"]:
    test[name + "_error"] = (test.dep_delay - test[name]).abs()
    print(name, mean_absolute_error(test.dep_delay, test[name]))
report = test.groupby("origin").agg(
    flights=("dep_delay", "size"),
    model_mae=("estimate_error", "mean"),
    baseline_mae=("baseline_error", "mean"),
)
print(report)
report.to_csv(Path(__file__).with_name("airports.csv"), float_format="%.3f")
