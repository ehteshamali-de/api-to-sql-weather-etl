import logging
import sqlite3
from src import config

logger = logging.getLogger(__name__)

UPSERT_SQL = """
INSERT INTO hourly_weather (
    city,
    forecast_time,
    temperature_c,
    humidity_pct,
    wind_speed_kmh,
    ingested_at
)
VALUES (?, ?, ?, ?, ?, ?)
ON CONFLICT(city, forecast_time) DO UPDATE SET
    temperature_c = excluded.temperature_c,
    humidity_pct = excluded.humidity_pct,
    wind_speed_kmh = excluded.wind_speed_kmh,
    ingested_at = excluded.ingested_at;
"""


def init_database(conn: sqlite3.Connection) -> None:
    """Create warehouse tables if they do not exist yet."""
    schema_sql = config.SCHEMA_FILE_PATH.read_text(encoding="utf-8")
    conn.executescript(schema_sql)


def upsert_weather_rows(rows: list[tuple]) -> int:
    """Load transformed rows idempotently into SQLite and return total table row count."""
    if not rows:
        logger.warning("No rows provided to load.")
        return 0

    with sqlite3.connect(config.DB_PATH) as conn:
        init_database(conn)
        conn.executemany(UPSERT_SQL, rows)
        conn.commit()

        cursor = conn.execute("SELECT COUNT(*) FROM hourly_weather;")
        total_rows = cursor.fetchone()[0]

    logger.info("Upserted %d rows. Total rows in hourly_weather: %d", len(rows), total_rows)
    return total_rows