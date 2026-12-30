# Interview walkthrough and line-by-line code guide

This guide explains the **current code in [flight_delay_prediction.py](flight_delay_prediction.py)**. It is written in first person so I can practice explaining my decisions in a job interview. The code comments and line references describe the repository version reviewed for this guide; they are not a claim that every experiment was done in this exact order.

## How I would explain the project in an interview

**Question: What problem were you trying to solve?**

I split flights by calendar month, encoded route and schedule features, and compared a random forest against each airport's historical median delay.

**Question: What was the most important design decision?**

Missing delays were not assumed to be zero. The simple airport median was better than the forest in this particular test.

**Question: How did you work through it, step by step?**

1. I identified the business question and checked which dataset fields could answer it.
2. I read and prepared the records, paying attention to missing values, dates, joins and possible leakage.
3. I created features or SQL summaries using the code linked below.
4. I chose a simple comparison or baseline before interpreting the more complex method.
5. I evaluated results with the metric that matches the business question.
6. I checked limitations and saved results so another person could review them.

**Question: What would you improve next?**

I would test the approach on newer and more varied data, add checks for unusual inputs, and compare the practical cost of mistakes before recommending operational use.

## Code walkthrough: `flight_delay_prediction.py`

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
| 13 | `print("Missing delays:", data.dep_delay.isna().sum())` | Prints a check or result so I can inspect what the run produced. |
| 14 | `data = data.dropna(subset=columns).copy()` | Removes incomplete rows for the relevant step and stores the result in data. |
| 15 | `data["weekday"] = pd.to_datetime(` | Creates or updates column "weekday" in data using pd.to_datetime(. |
| 16 | `    dict(year=2013, month=data.month, day=data.day)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 17 | `).dt.weekday` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 18 | `# Save the last quarter for testing.` | Documents the reason for the next operation:  |
| 19 | `train = data[data.month &lt;= 9]` | Assigns the expression data[data.month <= 9] to train; this prepares a value used by the next analysis step. |
| 20 | `test = data[data.month &gt; 9].copy()` | Assigns the expression data[data.month > 9].copy() to test; this prepares a value used by the next analysis step. |
| 21 | ` ` | Blank line separating logical steps for readability. |
| 22 | ` ` | Blank line separating logical steps for readability. |
| 23 | `def inputs(frame):` | Starts the inputs helper function; its following indented lines implement this step. |
| 24 | `    return pd.get_dummies(` | Returns pd.get_dummies( to the caller as the result of this helper. |
| 25 | `        frame[["origin", "carrier", "hour", "weekday", "distance"]], dtype=int` | This line contributes frame[["origin", "carrier", "hour", "weekday", "distance"]], dtype=int to the surrounding operation; I would explain it together with the preceding and following lines. |
| 26 | `    )` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 27 | ` ` | Blank line separating logical steps for readability. |
| 28 | ` ` | Blank line separating logical steps for readability. |
| 29 | `x = inputs(train)` | Assigns the expression inputs(train) to x; this prepares a value used by the next analysis step. |
| 30 | `# Keep the same route and airline columns in both sets.` | Documents the reason for the next operation:  |
| 31 | `x_test = inputs(test).reindex(columns=x.columns, fill_value=0)` | Assigns the expression inputs(test).reindex(columns=x.columns, fill_value=0) to x_test; this prepares a value used by the next analysis step. |
| 32 | `model = RandomForestRegressor(` | Assigns the expression RandomForestRegressor( to model; this prepares a value used by the next analysis step. |
| 33 | `    n_estimators=40, max_depth=10, min_samples_leaf=80, random_state=42` | Assigns the expression 40, max_depth=10, min_samples_leaf=80, random_state=42 to n_estimators; this prepares a value used by the next analysis step. |
| 34 | `)` | Closes or separates the multiline expression begun above; it does not run a separate analysis step. |
| 35 | `model.fit(x, train.dep_delay)` | Fits model on the specified training inputs and labels; this is the learning step. |
| 36 | `test["estimate"] = model.predict(x_test)` | Creates or updates column "estimate" in test using model.predict(x_test). |
| 37 | `# Use each airport's training median as a reference.` | Documents the reason for the next operation:  |
| 38 | `test["baseline"] = test.origin.map(train.groupby("origin").dep_delay.median())` | Creates or updates column "baseline" in test using test.origin.map(train.groupby("origin").dep_delay.median()). |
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

## Files to open during an interview

- [Main script](flight_delay_prediction.py) — point to the exact operation while explaining it.
- [README](README.md) — discuss the measured outcomes and limitations.

**Important:** This guide documents the current main Python script. Other scripts, SQL, notebooks and dashboards in this repository may have additional implementation details; they are not covered line by line here.
