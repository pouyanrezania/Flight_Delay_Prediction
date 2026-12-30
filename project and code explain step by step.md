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

The table follows the actual file **line by line**, including imports, comments and lines that continue a longer expression. For multiline Python statements, read adjacent rows together. Explanations describe what the code does and why that operation belongs in the analysis.

| Line | Code | What it does and why I used it |
|---:|---|---|
| 1 | `"""Evaluate departure delay estimates for New York flights."""` | Module or function description, included to explain the purpose of this code. |
| 2 | ` ` | Blank line separating logical steps for readability. |
| 3 | `from pathlib import Path` | Imports Path from pathlib so this script can use those functions or models. |
| 4 | `import sys` | Imports sys for the data-processing or program operations used below. |
| 5 | `import pandas as pd` | Imports pandas as pd for the data-processing or program operations used below. |
| 6 | `from sklearn.ensemble import RandomForestRegressor` | Imports RandomForestRegressor from sklearn.ensemble so this script can use those functions or models. |
| 7 | `from sklearn.metrics import mean_absolute_error` | Imports mean_absolute_error from sklearn.metrics so this script can use those functions or models. |
| 8 | ` ` | Blank line separating logical steps for readability. |
| 9 | `source = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/nycflights13/flights.csv"` | Assigns the expression "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/nycflights13/flights.csv" to source; this prepares a value used by the next analysis step. |
| 10 | `columns = ["month", "day", "hour", "carrier", "origin", "distance", "dep_delay"]` | Assigns the expression ["month", "day", "hour", "carrier", "origin", "distance", "dep_delay"] to columns; this prepares a value used by the next analysis step. |
| 11 | `data = pd.read_csv(sys.argv[1] if len(sys.argv) &gt; 1 else source, usecols=columns)` | Reads the specified CSV into data for analysis. |
| 12 | `# A missing delay doesn't mean an on-time flight.` | Documents the reason for the next operation:  |
| 13 | `print("Missing delays:", data.dep_delay.isna().sum())` | Reports unknown delay outcomes before filtering, rather than silently treating missing observations as zero. |
| 14 | `data = data.dropna(subset=columns).copy()` | Removes rows missing the fields required for the forecast and makes the eligible sample explicit. |
| 15 | `data["weekday"] = pd.to_datetime(` | Creates or updates column "weekday" in data using pd.to_datetime(. |
| 16 | `    dict(year=2013, month=data.month, day=data.day)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 17 | `).dt.weekday` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 18 | `# Save the last quarter for testing.` | Documents the reason for the next operation:  |
| 19 | `train = data[data.month &lt;= 9]` | The model trains on the earlier nine months, preserving chronological evaluation. |
| 20 | `test = data[data.month &gt; 9].copy()` | Assigns the expression data[data.month > 9].copy() to test; this prepares a value used by the next analysis step. |
| 21 | ` ` | Blank line separating logical steps for readability. |
| 22 | ` ` | Blank line separating logical steps for readability. |
| 23 | `def inputs(frame):` | Starts the inputs helper function; its following indented lines implement this step. |
| 24 | `    return pd.get_dummies(` | Returns pd.get_dummies( to the caller as the result of this helper. |
| 25 | `        frame[["origin", "carrier", "hour", "weekday", "distance"]], dtype=int` | This line contributes frame[["origin", "carrier", "hour", "weekday", "distance"]], dtype=int to the surrounding operation; The code shows it together with the preceding and following lines. |
| 26 | `    )` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 27 | ` ` | Blank line separating logical steps for readability. |
| 28 | ` ` | Blank line separating logical steps for readability. |
| 29 | `x = inputs(train)` | Assigns the expression inputs(train) to x; this prepares a value used by the next analysis step. |
| 30 | `# Keep the same route and airline columns in both sets.` | Documents the reason for the next operation:  |
| 31 | `x_test = inputs(test).reindex(columns=x.columns, fill_value=0)` | Keeps exactly the same dummy-feature columns and order at prediction time. |
| 32 | `model = RandomForestRegressor(` | Assigns the expression RandomForestRegressor( to model; this prepares a value used by the next analysis step. |
| 33 | `    n_estimators=40, max_depth=10, min_samples_leaf=80, random_state=42` | Assigns the expression 40, max_depth=10, min_samples_leaf=80, random_state=42 to n_estimators; this prepares a value used by the next analysis step. |
| 34 | `)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 35 | `model.fit(x, train.dep_delay)` | Fits model on the specified training inputs and labels; this is the learning step. |
| 36 | `test["estimate"] = model.predict(x_test)` | Creates or updates column "estimate" in test using model.predict(x_test). |
| 37 | `# Use each airport's training median as a reference.` | Documents the reason for the next operation:  |
| 38 | `test["baseline"] = test.origin.map(train.groupby("origin").dep_delay.median())` | Uses only historical training data to establish a simple airport-level baseline. |
| 39 | `for name in ["estimate", "baseline"]:` | Loops over ["estimate", "baseline"], assigning each item to name so the same operation runs for every item. |
| 40 | `    test[name + "_error"] = (test.dep_delay - test[name]).abs()` | Creates or updates column name + "_error" in test using (test.dep_delay - test[name]).abs(). |
| 41 | `    print(name, mean_absolute_error(test.dep_delay, test[name]))` | Prints a check or result so I can inspect what the run produced. |
| 42 | `report = test.groupby("origin").agg(` | Groups records into meaningful categories and stores the grouped result in report. |
| 43 | `    flights=("dep_delay", "size"),` | Assigns the expression ("dep_delay", "size"), to flights; this prepares a value used by the next analysis step. |
| 44 | `    model_mae=("estimate_error", "mean"),` | Assigns the expression ("estimate_error", "mean"), to model_mae; this prepares a value used by the next analysis step. |
| 45 | `    baseline_mae=("baseline_error", "mean"),` | Assigns the expression ("baseline_error", "mean"), to baseline_mae; this prepares a value used by the next analysis step. |
| 46 | `)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 47 | `print(report)` | Prints a check or result so I can inspect what the run produced. |
| 48 | `report.to_csv(Path(__file__).with_name("airports.csv"), float_format="%.3f")` | Exports the report results to CSV so they can be reviewed independently of the code. |
| 49 | ` ` | Blank line separating logical steps for readability. |


## Supporting Python and SQL files

## [operations.py](operations.py)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `"""Find the scheduled hours with the largest departure delay burden."""` | Documents the script or function's purpose. |
| 2 | ` ` | Spacing separates the next logical step. |
| 3 | `import sqlite3` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 4 | `import sys` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 5 | `from pathlib import Path` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 6 | `import pandas as pd` | Imports a Python library or helper used for data loading, calculation, modeling, or exporting. |
| 7 | ` ` | Spacing separates the next logical step. |
| 8 | `root = Path(__file__).resolve().parent` | Stores an intermediate value or configuration that the following code uses. |
| 9 | `url = "https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/nycflights13/flights.csv"` | Stores an intermediate value or configuration that the following code uses. |
| 10 | `data = pd.read_csv(` | Reads selected source records into a structured format for analysis. |
| 11 | `    sys.argv[1] if len(sys.argv) &gt; 1 else url, usecols=["origin", "hour", "dep_delay"]` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 12 | `)` | Closes the list, function call, or mapping begun on earlier lines. |
| 13 | `assert len(data) == 336776 and data.dep_delay.isna().sum() == 8255` | Reports unknown delay outcomes before filtering, rather than silently treating missing observations as zero. |
| 14 | `with sqlite3.connect(":memory:") as db:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 15 | `    # Keep the original rows for a second check in pandas.` | Explains the reason for the next data-processing step. |
| 16 | `    data.to_sql("flights", db, index=False)` | Loads records into a database for SQL aggregation and reconciliation. |
| 17 | `    report = pd.read_sql_query((root / "windows.sql").read_text(), db)` | Stores an intermediate value or configuration that the following code uses. |
| 18 | ` ` | Spacing separates the next logical step. |
| 19 | `# Check each group against the original rows.` | Explains the reason for the next data-processing step. |
| 20 | `for r in report.itertuples():` | Repeats the same operation for each table, record, model, or reporting group. |
| 21 | `    subset = data[(data.origin == r.origin) &amp; (data.hour == r.hour)].dep_delay` | Stores an intermediate value or configuration that the following code uses. |
| 22 | `    assert len(subset) == r.scheduled and subset.count() == r.observed` | Checks an expected property and stops if the data or result is inconsistent. |
| 23 | `    assert subset.clip(lower=0).sum() == r.delay_minutes` | For operational burden, early departures do not cancel positive delay minutes on other flights. |
| 24 | `    assert (subset &gt;= 15).sum() == r.late` | Checks an expected property and stops if the data or result is inconsistent. |
| 25 | `assert report.priority.eq(1).sum() == 3` | Checks an expected property and stops if the data or result is inconsistent. |
| 26 | `report.to_csv(root / "windows.csv", index=False)` | Saves results so someone can inspect the output without rerunning every step. |
| 27 | `print(report[report.priority == 1].to_string(index=False))` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 28 | `print("Rows outside the volume cutoff:", len(data) - report.scheduled.sum())` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 29 | ` ` | Spacing separates the next logical step. |

## [windows.sql](windows.sql)

This file contributes to data preparation, calculation, validation, or reporting. The explanations follow the source line numbers.

| Line | Actual code | Why this step is here |
|---:|---|---|
| 1 | `-- Count missing departures separately so they do not dilute the rate.` | This SQL comment explains the purpose of the next query section. |
| 2 | `WITH hours AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 3 | ` SELECT origin, hour, count(*) AS scheduled, count(dep_delay) AS observed,` | Selects the fields and calculated measures required by the report. |
| 4 | `        sum(CASE WHEN dep_delay &gt;= 15 THEN 1 ELSE 0 END) AS late,` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 5 | `        sum(CASE WHEN dep_delay &gt; 0 THEN dep_delay ELSE 0 END) AS delay_minutes` | Adds values or indicator flags across the relevant group to measure volume or amount. |
| 6 | ` FROM flights` | Sets the source table for this query step. |
| 7 | ` GROUP BY origin, hour` | Groups rows at the required reporting level so counts and totals are not mixed. |
| 8 | `), eligible AS (` | Defines or separates a common table expression (CTE) so intermediate totals can be inspected before the final result. |
| 9 | ` SELECT *, scheduled-observed AS missing,` | Selects the fields and calculated measures required by the report. |
| 10 | `        round(100.0*late/observed,2) AS late_pct,` | Rounds the reported metric for presentation, after the underlying calculation. |
| 11 | `        row_number() OVER (PARTITION BY origin ORDER BY delay_minutes DESC,hour) AS priority` | Assigns a sequence number within each group to identify a single record or rank an operational priority. |
| 12 | ` FROM hours WHERE observed &gt;= 1000` | Sets the source table for this query step. |
| 13 | `)` | Closes the preceding SQL expression or CTE. |
| 14 | `SELECT * FROM eligible ORDER BY origin, priority` | Selects the fields and calculated measures required by the report. |
| 15 | ` ` | Spacing separates the next logical step. |



## Notes on interpretation

The code explanations describe the implementation, not proof of model generalization or business impact. Results should be interpreted using the documented data sources, validation approach, and limitations in [README](README.md).
