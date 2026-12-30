# Flight Delay Analysis | New York Airports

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

[More projects by Pouyan Rezania](https://github.com/pouyanrezania)
