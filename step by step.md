# Flight Delays | Which hour should an airport investigate?

## How I would explain it in an interview

At Newark I'd give two answers, depending on the team's goal. At 5 pm the airport accumulated the most delay minutes. At 8 pm a bigger share of departures were at least 15 minutes late. Here is how I got there.

I opened the flight records and found 8,255 rows with no departure delay. Calling them on time would lower the rate. I counted them separately in [SQL](windows.sql), grouped flights by scheduled local hour and ranked the groups within each airport. I kept groups with at least 1,000 known departures.

Next I took the 5 pm Newark row back to [pandas](operations.py). There were 8,700 scheduled departures and 298 missing delays. Of the 8,402 remaining flights, 3,103 were late by at least 15 minutes. That's where 36.93% comes from. I repeated that check for every row.

For the forecasting part, I held back the last three months and compared a random forest with the airport median. The median had a smaller error at every airport. I'd use it as a starting point and check weather and incoming aircraft before trying a more complicated model. These historical figures alone can't tell me whether adding staff would help.

## A closer look at the code

- `data.dep_delay.isna().sum()`: Reports unknown delay outcomes before filtering, rather than silently treating missing observations as zero.
- `data.dropna(subset=columns)`: Removes rows missing the fields required for the forecast and makes the eligible sample explicit.
- `data[data.month <= 9]`: The model trains on the earlier nine months, preserving chronological evaluation.
- `reindex(columns=x.columns, fill_value=0)`: Keeps exactly the same dummy-feature columns and order at prediction time.
- `train.groupby("origin").dep_delay.median()`: Uses only historical training data to establish a simple airport-level baseline.
- `subset.clip(lower=0).sum()`: For operational burden, early departures do not cancel positive delay minutes on other flights.

[Full line-by-line reference for the earlier version](https://github.com/pouyanrezania/Flight_Delay_Prediction/blob/87c80a44bfc13aac2be89c85a54068c341e79200/step%20by%20step.md) · [Back to the project](README.md)
