# Project and Code Explain Step by Step

This document describes the project workflow and explains the code in the repository. Line numbers refer to the linked source files. For multiline statements, the explanation should be read together with the surrounding lines.

## Project overview

I split flights by calendar month, encoded route and schedule features, and compared a random forest against each airport's historical median delay.

## Main technical decision

Missing delays were not assumed to be zero. The simple airport median was better than the forest in this particular test.

## Project workflow

1. Load the 2013 NYC flight records, including schedule, route and departure-delay fields.
2. Count missing delay values, then exclude them rather than treating unknown delays as on-time flights.
3. Create weekday features from calendar dates and encode categorical route and carrier inputs.
4. Train the forest on January–September flights and reserve October–December for testing.
5. Align test dummy columns to the training schema, then predict departure delay in minutes.
6. Compare model MAE with each airport's training-period median; separately rank operational hours in SQL.

## Key code decisions

- `data.dep_delay.isna().sum()`: Reports unknown delay outcomes before filtering, rather than silently treating missing observations as zero.
- `data.dropna(subset=columns)`: Removes rows missing the fields required for the forecast and makes the eligible sample explicit.
- `data[data.month <= 9]`: The model trains on the earlier nine months, preserving chronological evaluation.
- `reindex(columns=x.columns, fill_value=0)`: Keeps exactly the same dummy-feature columns and order at prediction time.
- `train.groupby("origin").dep_delay.median()`: Uses only historical training data to establish a simple airport-level baseline.
- `subset.clip(lower=0).sum()`: For operational burden, early departures do not cancel positive delay minutes on other flights.

## Main source file: `flight_delay_prediction.py`

The table follows the source file in order and keeps the original line numbers. Empty lines and closing punctuation are omitted; read multiline expressions together.

| Line | Code | What it does and why I used it |
|---:|---|---|
| 1 | `"""Evaluate departure delay estimates for New York flights."""` | States the purpose of this script or function for readers of the source. |
| 3 | `from pathlib import Path` | Makes Path available from pathlib for the operations in this script. |
| 4 | `import sys` | Makes sys available from the installed Python package for the operations in this script. |
| 5 | `import pandas as pd` | Makes pandas as pd available from the installed Python package for the operations in this script. |
| 6 | `from sklearn.ensemble import RandomForestRegressor` | Makes RandomForestRegressor available from sklearn.ensemble for the operations in this script. |
| 7 | `from sklearn.metrics import mean_absolute_error` | Makes mean_absolute_error available from sklearn.metrics for the operations in this script. |
| 9 | `source = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/nycflights13/flights.csv"` | Creates source from the stated expression, retaining this intermediate result for the next calculation. |
| 10 | `columns = ["month", "day", "hour", "carrier", "origin", "distance", "dep_delay"]` | Stores ["month", "day", "hour", "carrier", "origin", "distance", "dep_delay"] in columns; this value is used by the following analysis step. |
| 11 | `data = pd.read_csv(sys.argv[1] if len(sys.argv) &gt; 1 else source, usecols=columns)` | Reads the selected CSV columns into a pandas table, keeping source loading separate from transformations. |
| 12 | `# A missing delay doesn't mean an on-time flight.` | A missing delay doesn't mean an on-time flight. This documents the choice immediately below. |
| 13 | `print("Missing delays:", data.dep_delay.isna().sum())` | Counts missing departure delays instead of treating them as on-time flights. |
| 14 | `data = data.dropna(subset=columns).copy()` | Removes flights missing required inputs or the outcome; the excluded rows should remain visible in the data-quality summary. |
| 15 | `data["weekday"] = pd.to_datetime(` | Parses dates into a consistent datetime type for cutoff and grouping calculations. |
| 16 | `    dict(year=2013, month=data.month, day=data.day)` | Executes or configures dict(year=2013, month=data.month, day=data.day) within the current processing step. |
| 17 | `).dt.weekday` | Creates day-of-week information from 2013 flight dates. |
| 18 | `# Save the last quarter for testing.` | Save the last quarter for testing. This documents the choice immediately below. |
| 19 | `train = data[data.month &lt;= 9]` | Uses January–September for training so the model is evaluated on later months. |
| 20 | `test = data[data.month &gt; 9].copy()` | Holds October–December aside for testing. |
| 23 | `def inputs(frame):` | Defines inputs as a reusable unit, keeping its inputs and output separate from the rest of the pipeline. |
| 24 | `    return pd.get_dummies(` | Encodes airport and airline categories as indicator columns. |
| 25 | `        frame[["origin", "carrier", "hour", "weekday", "distance"]], dtype=int` | Executes or configures frame[["origin", "carrier", "hour", "weekday", "distance"]], dtype=int within the current processing step. |
| 29 | `x = inputs(train)` | Stores inputs(train) in x; this value is used by the following analysis step. |
| 30 | `# Keep the same route and airline columns in both sets.` | Keep the same route and airline columns in both sets. This documents the choice immediately below. |
| 31 | `x_test = inputs(test).reindex(columns=x.columns, fill_value=0)` | Matches test columns to the training feature schema; unseen categories are not given new model inputs. |
| 32 | `model = RandomForestRegressor(` | Stores RandomForestRegressor( in model; this value is used by the following analysis step. |
| 33 | `    n_estimators=40, max_depth=10, min_samples_leaf=80, random_state=42` | Stores 40, max_depth=10, min_samples_leaf=80, random_state=42 in n_estimators; this value is used by the following analysis step. |
| 35 | `model.fit(x, train.dep_delay)` | Fits the model using the explicitly supplied training features and targets. |
| 36 | `test["estimate"] = model.predict(x_test)` | Generates predictions on the supplied feature rows for later error measurement. |
| 37 | `# Use each airport's training median as a reference.` | Use each airport's training median as a reference. This documents the choice immediately below. |
| 38 | `test["baseline"] = test.origin.map(train.groupby("origin").dep_delay.median())` | Calculates each airport's historical median delay as a simple benchmark. |
| 39 | `for name in ["estimate", "baseline"]:` | Repeats the following operation for each name taken from ["estimate", "baseline"]. |
| 40 | `    test[name + "_error"] = (test.dep_delay - test[name]).abs()` | Stores (test.dep_delay - test[name]).abs() in test[name + "_error"]; this value is used by the following analysis step. |
| 41 | `    print(name, mean_absolute_error(test.dep_delay, test[name]))` | Executes or configures print(name, mean_absolute_error(test.dep_delay, test[name])) within the current processing step. |
| 42 | `report = test.groupby("origin").agg(` | Groups observations at the reporting level required by the question. |
| 43 | `    flights=("dep_delay", "size"),` | Stores ("dep_delay", "size"), in flights; this value is used by the following analysis step. |
| 44 | `    model_mae=("estimate_error", "mean"),` | Stores ("estimate_error", "mean"), in model_mae; this value is used by the following analysis step. |
| 45 | `    baseline_mae=("baseline_error", "mean"),` | Stores ("baseline_error", "mean"), in baseline_mae; this value is used by the following analysis step. |
| 47 | `print(report)` | Executes or configures print(report) within the current processing step. |
| 48 | `report.to_csv(Path(__file__).with_name("airports.csv"), float_format="%.3f")` | Exports the resulting table as CSV so the calculation can be checked independently. |


## Supporting Python and SQL files

## [operations.py](operations.py)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `"""Find the scheduled hours with the largest departure delay burden."""` | States the purpose of this script or function for readers of the source. |
| 3 | `import sqlite3` | Makes sqlite3 available from the installed Python package for the operations in this script. |
| 4 | `import sys` | Makes sys available from the installed Python package for the operations in this script. |
| 5 | `from pathlib import Path` | Makes Path available from pathlib for the operations in this script. |
| 6 | `import pandas as pd` | Makes pandas as pd available from the installed Python package for the operations in this script. |
| 8 | `root = Path(__file__).resolve().parent` | Stores Path(__file__).resolve().parent in root; this value is used by the following analysis step. |
| 9 | `url = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/nycflights13/flights.csv"` | Creates url from the stated expression, retaining this intermediate result for the next calculation. |
| 10 | `data = pd.read_csv(` | Reads the selected CSV columns into a pandas table, keeping source loading separate from transformations. |
| 11 | `    sys.argv[1] if len(sys.argv) &gt; 1 else url, usecols=["origin", "hour", "dep_delay"]` | Executes or configures sys.argv[1] if len(sys.argv) > 1 else url, usecols=["origin", "hour", "dep_delay"] within the current processing step. |
| 13 | `assert len(data) == 336776 and data.dep_delay.isna().sum() == 8255` | Counts missing departure delays instead of treating them as on-time flights. |
| 14 | `with sqlite3.connect(":memory:") as db:` | Uses a context manager for sqlite3.connect(":memory:") as db so the file or database resource is released after this block. |
| 15 | `    # Keep the original rows for a second check in pandas.` | Keep the original rows for a second check in pandas. This documents the choice immediately below. |
| 16 | `    data.to_sql("flights", db, index=False)` | Copies source records into SQLite for relational calculations. |
| 17 | `    report = pd.read_sql_query((root / "windows.sql").read_text(), db)` | Stores pd.read_sql_query((root / "windows.sql").read_text(), db) in report; this value is used by the following analysis step. |
| 19 | `# Check each group against the original rows.` | Check each group against the original rows. This documents the choice immediately below. |
| 20 | `for r in report.itertuples():` | Repeats the following operation for each r taken from report.itertuples(). |
| 21 | `    subset = data[(data.origin == r.origin) &amp; (data.hour == r.hour)].dep_delay` | Stores data[(data.origin == r.origin) & (data.hour == r.hour)].dep_delay in subset; this value is used by the following analysis step. |
| 22 | `    assert len(subset) == r.scheduled and subset.count() == r.observed` | Fails early if len(subset) == r.scheduled and subset.count() == r.observed is false, preventing an unexpected input from silently reaching the report. |
| 23 | `    assert subset.clip(lower=0).sum() == r.delay_minutes` | Counts positive delay minutes without allowing early flights to cancel out late flights. |
| 24 | `    assert (subset &gt;= 15).sum() == r.late` | Fails early if (subset >= 15).sum() == r.late is false, preventing an unexpected input from silently reaching the report. |
| 25 | `assert report.priority.eq(1).sum() == 3` | Fails early if report.priority.eq(1).sum() == 3 is false, preventing an unexpected input from silently reaching the report. |
| 26 | `report.to_csv(root / "windows.csv", index=False)` | Exports the resulting table as CSV so the calculation can be checked independently. |
| 27 | `print(report[report.priority == 1].to_string(index=False))` | Executes or configures print(report[report.priority == 1].to_string(index=False)) within the current processing step. |
| 28 | `print("Rows outside the volume cutoff:", len(data) - report.scheduled.sum())` | Totals the specified observations after the current filter or grouping. |

## [windows.sql](windows.sql)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- Count missing departures separately so they do not dilute the rate.` | Count missing departures separately so they do not dilute the rate. This comment states the rule for the following query. |
| 2 | `WITH hours AS (` | Starts named intermediate queries so aggregation and filtering can be separated. |
| 3 | ` SELECT origin, hour, count(*) AS scheduled, count(dep_delay) AS observed,` | Chooses the reporting fields and calculations for this query stage. |
| 4 | `        sum(CASE WHEN dep_delay &gt;= 15 THEN 1 ELSE 0 END) AS late,` | Sums the stated measure within the current group; the join grain must be correct first. |
| 5 | `        sum(CASE WHEN dep_delay &gt; 0 THEN dep_delay ELSE 0 END) AS delay_minutes` | Sums the stated measure within the current group; the join grain must be correct first. |
| 6 | ` FROM flights` | Identifies the source relation for the selected fields. |
| 7 | ` GROUP BY origin, hour` | Sets the level of aggregation, such as one row per order, customer, or month. |
| 8 | `), eligible AS (` | Adds the specified SQL expression or clause to the current query; its effect depends on the selected grouping and join keys. |
| 9 | ` SELECT *, scheduled-observed AS missing,` | Chooses the reporting fields and calculations for this query stage. |
| 10 | `        round(100.0*late/observed,2) AS late_pct,` | Adds the specified SQL expression or clause to the current query; its effect depends on the selected grouping and join keys. |
| 11 | `        row_number() OVER (PARTITION BY origin ORDER BY delay_minutes DESC,hour) AS priority` | Restarts the window calculation for each entity instead of mixing all records. |
| 12 | ` FROM hours WHERE observed &gt;= 1000` | Identifies the source relation for the selected fields. |
| 14 | `SELECT * FROM eligible ORDER BY origin, priority` | Chooses the reporting fields and calculations for this query stage. |



## Notes on interpretation

The code explanations describe the implementation, not proof of model generalization or business impact. Results should be interpreted using the documented data sources, validation approach, and limitations in [README](README.md).
