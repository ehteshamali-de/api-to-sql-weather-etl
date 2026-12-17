import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

API_BASE_URL = os.getenv("API_BASE_URL", "https://api.open-meteo.com/v1/forecast")
DB_PATH = BASE_DIR / os.getenv("DB_PATH", "weather_warehouse.db")
RAW_DATA_DIR = BASE_DIR / os.getenv("RAW_DATA_DIR", "data/raw")
LOG_FILE_PATH = BASE_DIR / os.getenv("LOG_FILE_PATH", "logs/pipeline.log")
SCHEMA_FILE_PATH = BASE_DIR / "sql" / "create_tables.sql"

# Target cities with latitude and longitude
CITIES = [
    {"name": "Islamabad", "latitude": 33.6844, "longitude": 73.0479},
    {"name": "London", "latitude": 51.5074, "longitude": -0.1278},
    {"name": "New York", "latitude": 40.7128, "longitude": -74.0060},
    {"name": "Tokyo", "latitude": 35.6762, "longitude": 139.6503},
]

HOURLY_METRICS = "temperature_2m,relative_humidity_2m,wind_speed_10m"