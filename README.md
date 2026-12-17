# API-to-SQL Weather ETL Pipeline

An automated, idempotent Python ETL pipeline that extracts live 7-day hourly weather forecasts from the **Open-Meteo REST API**, validates and flattens nested JSON arrays into tabular records, and upserts them into an **SQLite** data warehouse.

## Architecture & Data Flow

1. **Extract (`src/extract.py`)**: Queries the Open-Meteo Forecast API for multiple global cities (Islamabad, London, New York, Tokyo) with HTTP status validation and archives raw JSON payloads to `data/raw/` for replayability.
2. **Transform (`src/transform.py`)**: Flattens parallel nested JSON arrays (`time`, `temperature_2m`, `relative_humidity_2m`, `wind_speed_10m`) into row-level records, enforces physical boundary checks, and attaches UTC ingestion timestamps.
3. **Load (`src/load.py`)**: Loads records into SQLite (`hourly_weather`) using a composite primary key `(city, forecast_time)` and `ON CONFLICT DO UPDATE` (`UPSERT`) logic so repeated pipeline runs never create duplicate rows.
4. **Analyze (`sql/analytics_queries.sql`)**: Runs aggregation and window-function (`RANK()`) queries to surface city temperature ranges and peak conditions.

## Project Structure

```text
api-to-sql-weather-etl/
├── .env.example              # Environment configuration template
├── .gitignore                # Excludes .env, local .db files, raw archives, and logs
├── requirements.txt          # Python dependencies
├── README.md                 # Project documentation
├── sql/
│   ├── create_tables.sql     # Warehouse DDL with composite PRIMARY KEY
│   └── analytics_queries.sql # GROUP BY & RANK() window function queries
└── src/
    ├── config.py             # Environment & city coordinate configuration
    ├── extract.py            # REST API client & raw JSON archival
    ├── transform.py          # JSON array flattening & data quality validation
    ├── load.py               # Idempotent SQLite UPSERT loader
    └── main.py               # Pipeline orchestrator & structured logging
```

## Setup & Usage

```bash
# 1. Clone the repository
git clone [https://github.com/ehteshamali-de/api-to-sql-weather-etl.git](https://github.com/ehteshamali-de/api-to-sql-weather-etl.git)
cd api-to-sql-weather-etl

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env

# 4. Run the ETL pipeline
python -m src.main
```

## Sample Execution Output

```text
2026-12-17 10:44:47,448 | INFO     | __main__ | === Starting API-to-SQL Weather ETL Pipeline ===
2026-12-17 10:44:55,708 | INFO     | src.extract | Extraction complete: 4/4 cities succeeded.
2026-12-17 10:44:55,710 | INFO     | src.transform | Transformation complete: 672 clean hourly records ready.
2026-12-17 10:44:55,721 | INFO     | src.load | Upserted 672 rows. Total rows in hourly_weather: 672
2026-12-17 10:44:55,723 | INFO     | __main__ | === Pipeline Finished Successfully (Warehouse rows: 672) ===

--- City Weather Forecast Summary (Next 7 Days) ---
City         | Hours | Min °C  | Avg °C  | Max °C  | Peak Wind
--------------------------------------------------------------
Islamabad    | 168   | 5.0     | 11.0    | 17.6    | 11.6     
London       | 168   | 3.4     | 7.3     | 10.2    | 22.0     
New York     | 168   | -0.2    | 5.1     | 12.8    | 23.5     
Tokyo        | 168   | -2.4    | 4.0     | 15.4    | 15.7     
--------------------------------------------------------------
```