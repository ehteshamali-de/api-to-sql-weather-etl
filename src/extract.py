import json
import logging
from datetime import datetime, timezone
import requests
from src import config

logger = logging.getLogger(__name__)


def fetch_city_weather(city: dict) -> dict:
    """Fetch hourly forecast JSON from Open-Meteo for a single city."""
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "hourly": config.HOURLY_METRICS,
        "timezone": "auto",
    }

    logger.info("Fetching weather data for %s...", city["name"])
    response = requests.get(config.API_BASE_URL, params=params, timeout=15)
    response.raise_for_status()

    payload = response.json()
    save_raw_payload(city["name"], payload)
    return payload


def save_raw_payload(city_name: str, payload: dict) -> None:
    """Archive raw JSON response to disk for traceability and replay."""
    config.RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    date_tag = datetime.now(timezone.utc).strftime("%Y%m%d")
    safe_city = city_name.lower().replace(" ", "_")
    file_path = config.RAW_DATA_DIR / f"{safe_city}_{date_tag}.json"

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    logger.debug("Saved raw JSON archive to %s", file_path)


def extract_all_cities() -> list[tuple[str, dict]]:
    """Extract weather payloads for all configured cities."""
    results = []
    for city in config.CITIES:
        try:
            payload = fetch_city_weather(city)
            results.append((city["name"], payload))
        except requests.RequestException as exc:
            logger.error("Failed to extract data for %s: %s", city["name"], exc)

    logger.info("Extraction complete: %d/%d cities succeeded.", len(results), len(config.CITIES))
    return results