-- Count missing departures separately so they do not dilute the rate.
WITH hours AS (
 SELECT origin, hour, count(*) AS scheduled, count(dep_delay) AS observed,
        sum(CASE WHEN dep_delay >= 15 THEN 1 ELSE 0 END) AS late,
        sum(CASE WHEN dep_delay > 0 THEN dep_delay ELSE 0 END) AS delay_minutes
 FROM flights
 GROUP BY origin, hour
), eligible AS (
 SELECT *, scheduled-observed AS missing,
        round(100.0*late/observed,2) AS late_pct,
        row_number() OVER (PARTITION BY origin ORDER BY delay_minutes DESC,hour) AS priority
 FROM hours WHERE observed >= 1000
)
SELECT * FROM eligible ORDER BY origin, priority
