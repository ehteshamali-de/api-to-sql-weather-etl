import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def transform_city_payload(city_name: str, payload: dict) -> list[tuple]:
    """Flatten nested hourly arrays into validated relational row tuples."""
    hourly = payload.get("hourly", {})
    times = hourly.get("time", [])
    temps = hourly.get("temperature_2m", [])
    humidities = hourly.get("relative_humidity_2m", [])
    winds = hourly.get("wind_speed_10m", [])

    ingested_at = datetime.now(timezone.utc).isoformat()
    clean_rows = []
    skipped = 0

    for forecast_time, temp, humidity, wind in zip(times, temps, humidities, winds):
        # Data quality validation rules
        if not forecast_time or temp is None:
            skipped += 1
            continue
        if not (-90.0 <= float(temp) <= 65.0):
            logger.warning("Out-of-bounds temperature (%s) for %s at %s", temp, city_name, forecast_time)
            skipped += 1
            continue

        clean_rows.append((
            city_name,
            forecast_time,
            float(temp),
            int(humidity) if humidity is not None else None,
            float(wind) if wind is not None else None,
            ingested_at,
        ))

    if skipped:
        logger.warning("Skipped %d invalid rows for %s.", skipped, city_name)

    return clean_rows


def transform_all(raw_extractions: list[tuple[str, dict]]) -> list[tuple]:
    """Transform all extracted city payloads into a single flat list of rows."""
    all_rows = []
    for city_name, payload in raw_extractions:
        city_rows = transform_city_payload(city_name, payload)
        all_rows.extend(city_rows)

    logger.info("Transformation complete: %d clean hourly records ready.", len(all_rows))
    return all_rows