CREATE TABLE IF NOT EXISTS hourly_weather (
    city TEXT NOT NULL,
    forecast_time TEXT NOT NULL,
    temperature_c REAL,
    humidity_pct INTEGER,
    wind_speed_kmh REAL,
    ingested_at TEXT NOT NULL,
    PRIMARY KEY (city, forecast_time)
);