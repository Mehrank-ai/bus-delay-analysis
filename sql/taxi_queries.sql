-- Lab manual queries 1 to 10 (Week 11), limited to one month as the project asks.
-- January 2018 is only a placeholder. In the console, replace both dates with the month your instructor gave you.
-- The Part 3 notebook changes the dates for you.

-- Q1. Total trips and total revenue
SELECT COUNT(*) AS total_trips, SUM(total_amount) AS total_revenue
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE pickup_datetime >= '2018-01-01' AND pickup_datetime < '2018-02-01';

-- Q2. Average distance and duration
SELECT AVG(trip_distance) AS avg_distance,
       AVG(TIMESTAMP_DIFF(dropoff_datetime, pickup_datetime, MINUTE)) AS avg_trip_minutes
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE pickup_datetime >= '2018-01-01' AND pickup_datetime < '2018-02-01';

-- Q3. Busiest hours
SELECT EXTRACT(HOUR FROM pickup_datetime) AS hour, COUNT(*) AS num_trips
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE pickup_datetime >= '2018-01-01' AND pickup_datetime < '2018-02-01'
GROUP BY hour
ORDER BY num_trips DESC;

-- Q4. Weekday and weekend trips (1 = Sunday, 7 = Saturday)
SELECT EXTRACT(DAYOFWEEK FROM pickup_datetime) AS weekday, COUNT(*) AS trips
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE pickup_datetime >= '2018-01-01' AND pickup_datetime < '2018-02-01'
GROUP BY weekday
ORDER BY weekday;

-- Q5. Top 10 pickup locations by revenue
SELECT pickup_location_id, SUM(total_amount) AS revenue
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE pickup_datetime >= '2018-01-01' AND pickup_datetime < '2018-02-01'
GROUP BY pickup_location_id
ORDER BY revenue DESC
LIMIT 10;

-- Q6. Busiest pickup and dropoff pairs
SELECT pickup_location_id, dropoff_location_id, COUNT(*) AS trip_count
FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
WHERE pickup_datetime >= '2018-01-01' AND pickup_datetime < '2018-02-01'
GROUP BY pickup_location_id, dropoff_location_id
ORDER BY trip_count DESC
LIMIT 10;

-- Q7. Average total amount by distance bucket
WITH buckets AS (
  SELECT CASE WHEN trip_distance < 1 THEN '0-1 miles'
              WHEN trip_distance < 3 THEN '1-3 miles'
              WHEN trip_distance < 7 THEN '3-7 miles'
              ELSE '7+ miles' END AS distance_bucket,
         total_amount
  FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
  WHERE pickup_datetime >= '2018-01-01' AND pickup_datetime < '2018-02-01'
)
SELECT distance_bucket, AVG(total_amount) AS avg_fare
FROM buckets
GROUP BY distance_bucket
ORDER BY avg_fare;

-- Q8. Daily trips and 7-day rolling average
WITH daily AS (
  SELECT DATE(pickup_datetime) AS date, COUNT(*) AS trips
  FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
  WHERE pickup_datetime >= '2018-01-01' AND pickup_datetime < '2018-02-01'
  GROUP BY date
)
SELECT date, trips, AVG(trips) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS rolling_7day_avg
FROM daily
ORDER BY date;

-- Q9. Rank pickup locations by monthly revenue
WITH monthly AS (
  SELECT EXTRACT(MONTH FROM pickup_datetime) AS month, pickup_location_id, SUM(total_amount) AS revenue
  FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
  WHERE pickup_datetime >= '2018-01-01' AND pickup_datetime < '2018-02-01'
  GROUP BY month, pickup_location_id
)
SELECT month, pickup_location_id, revenue, RANK() OVER (PARTITION BY month ORDER BY revenue DESC) AS revenue_rank
FROM monthly
ORDER BY month, revenue_rank;

-- Q10. Unusual trips: very short time, long distance
WITH trips AS (
  SELECT trip_distance, TIMESTAMP_DIFF(dropoff_datetime, pickup_datetime, MINUTE) AS duration_minutes
  FROM `bigquery-public-data.new_york_taxi_trips.tlc_yellow_trips_2018`
  WHERE pickup_datetime >= '2018-01-01' AND pickup_datetime < '2018-02-01'
)
SELECT *
FROM trips
WHERE duration_minutes < 2 AND trip_distance > 2
ORDER BY trip_distance DESC;
