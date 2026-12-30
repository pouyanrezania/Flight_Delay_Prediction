# Additional code walkthroughs — Python and SQL

These notes follow the **current source files**. I use them to practice explaining what I wrote, why a step matters, and what could go wrong. Each table follows physical source lines, including comments and multiline statements. Lines that continue a statement should be read together.

## Interview explanation

**How did I build the analysis?** I started with the source tables and their keys, prepared the fields needed for the question, checked totals or dates, compared the results with a baseline where relevant, and exported the outputs for review.

**Why did I use both Python and SQL?** Python helps me load files, check inputs, automate the process and evaluate models. SQL makes joins, aggregations, ranking and reconciliation easier to audit.

**How do I know the numbers are trustworthy?** I check row counts, missing data, time cutoffs, grouping levels, and source-to-report totals. I also describe what the available data cannot prove.

## [operations.py](operations.py)

**Interview prompt:** What does this file contribute? I would explain its role in the workflow, then walk through the key joins, filters, checks, and output statements below.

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
| 13 | `assert len(data) == 336776 and data.dep_delay.isna().sum() == 8255` | Checks an expected property and stops if the data or result is inconsistent. |
| 14 | `with sqlite3.connect(":memory:") as db:` | Opens a managed file, database, or archive context so resources are closed correctly. |
| 15 | `    # Keep the original rows for a second check in pandas.` | Explains the reason for the next data-processing step. |
| 16 | `    data.to_sql("flights", db, index=False)` | Loads records into a database for SQL aggregation and reconciliation. |
| 17 | `    report = pd.read_sql_query((root / "windows.sql").read_text(), db)` | Stores an intermediate value or configuration that the following code uses. |
| 18 | ` ` | Spacing separates the next logical step. |
| 19 | `# Check each group against the original rows.` | Explains the reason for the next data-processing step. |
| 20 | `for r in report.itertuples():` | Repeats the same operation for each table, record, model, or reporting group. |
| 21 | `    subset = data[(data.origin == r.origin) &amp; (data.hour == r.hour)].dep_delay` | Stores an intermediate value or configuration that the following code uses. |
| 22 | `    assert len(subset) == r.scheduled and subset.count() == r.observed` | Checks an expected property and stops if the data or result is inconsistent. |
| 23 | `    assert subset.clip(lower=0).sum() == r.delay_minutes` | Checks an expected property and stops if the data or result is inconsistent. |
| 24 | `    assert (subset &gt;= 15).sum() == r.late` | Checks an expected property and stops if the data or result is inconsistent. |
| 25 | `assert report.priority.eq(1).sum() == 3` | Checks an expected property and stops if the data or result is inconsistent. |
| 26 | `report.to_csv(root / "windows.csv", index=False)` | Saves results so someone can inspect the output without rerunning every step. |
| 27 | `print(report[report.priority == 1].to_string(index=False))` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 28 | `print("Rows outside the volume cutoff:", len(data) - report.scheduled.sum())` | Continues the surrounding function, data definition, or expression; read it together with adjacent lines. |
| 29 | ` ` | Spacing separates the next logical step. |

## [windows.sql](windows.sql)

**Interview prompt:** What does this file contribute? I would explain its role in the workflow, then walk through the key joins, filters, checks, and output statements below.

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

## Questions I should be ready to answer

**Why not trust a successful run by itself?** Because a script can run without errors and still join records incorrectly, use a future date, or calculate a misleading denominator.

**What would you do with a new dataset?** I would inspect its schema and row counts, verify the keys and date definitions, rerun the checks, and compare outputs before interpreting any result.

**What is the main limitation?** The dataset and the chosen aggregation or training window determine which conclusions are supported. A dashboard is a summary, not independent proof of causation.
