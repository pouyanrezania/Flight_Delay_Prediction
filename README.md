# Flight Delays | Which hour should an airport investigate?

[My interview walkthrough](step%20by%20step.md) · [Portfolio](https://github.com/pouyanrezania)

If an airport team could review just one hour of departures, where should it start? I looked at 336,776 scheduled flights in 2013 and ranked departure hours by total minutes of delay. An early departure can't undo another flight's delay, so I counted only positive minutes.

| Airport | Local scheduled hour | Total delay minutes | At least 15 minutes late | Missing delays |
| --- | --- | ---: | ---: | ---: |
| Newark | 5–6 pm | 226,578 | 36.93% | 298 |
| JFK | 7–8 pm | 202,852 | 33.05% | 326 |
| LaGuardia | 7–8 pm | 163,539 | 32.07% | 307 |

I'd start with 5 pm at Newark for total minutes. If the goal were to reduce the share of delayed flights, I'd also check 8 pm. That hour had fewer total minutes but a higher late rate of 40.98%. I would check weather and route mix before recommending a staffing change.

## Build the operations report

Run `python3 operations.py` with pandas installed or add a local flights.csv path. [Python checks](operations.py) · [SQL ranking](windows.sql) · [All qualifying hours](windows.csv)

1. I kept all 8,255 missing delays visible in the input checks and excluded them from the rate denominator.
2. I used a minimum of 1,000 observed departures per airport and hour to avoid ranking tiny groups. This excluded 2,267 scheduled flights, including some with missing delays.
3. I ranked hours within each airport with ROW_NUMBER and cross-checked counts and minutes with pandas. The full-year report is separate from the forecast test below.

## Could a model predict the delay?

I tried to predict departure delays using a flight's schedule and route information. The simplest estimate was the most useful one in my test.

![Departure delays at three New York airports](results.svg)

Across **82,798 flights** in October–December 2013, the departure airport's historical median missed by 14.96 minutes on average. My random forest missed by 20.15 minutes.

| Airport | Test flights | Median error (MAE) | Forest error (MAE) |
|---|---:|---:|---:|
| Newark (EWR) | 29,083 | 16.97 | 21.73 |
| Kennedy (JFK) | 26,745 | 13.30 | 19.39 |
| LaGuardia (LGA) | 26,970 | 14.44 | 19.18 |

## How I checked the forecasts

I dropped 8,255 records without a recorded departure delay. Filling these with zero would have made them look on time. I kept negative delays because they represent early departures.

Next I split the year by date. I used January through September for training. I took the median delay for each airport in those months and used that number as a first guess for later flights.

For the forest I added the carrier, scheduled hour, weekday and distance. I aligned the test columns with the training columns so a new carrier wouldn't break the prediction step.

Finally, I averaged the absolute errors at each airport. Large delays can pull predictions upward when a model learns by minimizing squared errors. I'd try a median-based model and weather observations available before departure in a follow-up.

## Run

~~~bash
python3 -m pip install -r requirements.txt
python3 flight_delay_prediction.py
~~~

[Source code](flight_delay_prediction.py) · [Airport results](airports.csv)

The script reads [nycflights13 flights via Rdatasets](https://vincentarelbundock.github.io/Rdatasets/doc/nycflights13/flights.html). You can also pass a local copy of that CSV as the first argument. These results describe one historical quarter.
