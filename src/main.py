import logging
import sqlite3
from src import config
from src.extract import extract_all_cities
from src.transform import transform_all
from src.load import upsert_weather_rows


def setup_logging() -> None:
    """Configure structured logging to console and file."""
    config.LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(config.LOG_FILE_PATH, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def print_analytics_summary() -> None:
    """Run summary queries against the warehouse to verify loaded data."""
    queries_sql = (config.BASE_DIR / "sql" / "analytics_queries.sql").read_text(encoding="utf-8")
    summary_query = queries_sql.split(";")[0] + ";"

    with sqlite3.connect(config.DB_PATH) as conn:
        rows = conn.execute(summary_query).fetchall()

    print("\n--- City Weather Forecast Summary (Next 7 Days) ---")
    print(f"{'City':<12} | {'Hours':<5} | {'Min °C':<7} | {'Avg °C':<7} | {'Max °C':<7} | {'Peak Wind':<9}")
    print("-" * 62)
    for city, hours, min_t, avg_t, max_t, wind in rows:
        print(f"{city:<12} | {hours:<5} | {min_t:<7} | {avg_t:<7} | {max_t:<7} | {wind:<9}")
    print("-" * 62)


def run_pipeline() -> None:
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("=== Starting API-to-SQL Weather ETL Pipeline ===")

    raw_data = extract_all_cities()
    clean_rows = transform_all(raw_data)
    total_in_db = upsert_weather_rows(clean_rows)

    logger.info("=== Pipeline Finished Successfully (Warehouse rows: %d) ===", total_in_db)
    print_analytics_summary()


if __name__ == "__main__":
    run_pipeline()