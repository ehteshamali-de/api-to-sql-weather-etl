-- Query 1: City-level forecast summary
SELECT
    city,
    COUNT(*) AS total_hours,
    ROUND(MIN(temperature_c), 1) AS min_temp_c,
    ROUND(AVG(temperature_c), 1) AS avg_temp_c,
    ROUND(MAX(temperature_c), 1) AS max_temp_c,
    ROUND(MAX(wind_speed_kmh), 1) AS peak_wind_kmh
FROM hourly_weather
GROUP BY city
ORDER BY avg_temp_c DESC;

-- Query 2: Warmest forecast hour per city using a Window Function
WITH ranked_hours AS (
    SELECT
        city,
        forecast_time,
        temperature_c,
        humidity_pct,
        RANK() OVER (PARTITION BY city ORDER BY temperature_c DESC, forecast_time ASC) AS temp_rank
    FROM hourly_weather
)
SELECT
    city,
    forecast_time AS warmest_hour,
    temperature_c AS max_temp_c,
    humidity_pct
FROM ranked_hours
WHERE temp_rank = 1
ORDER BY max_temp_c DESC;