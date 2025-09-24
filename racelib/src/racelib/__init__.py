"""RaceLib - Weather data fetching for race events."""

from .config import (
    BOULDER_CO,
    Location,
    WeatherConfig,
)
from .downloaders import DownloadError, DownloadResult, download_api_bulk
from .utility import get_date_range, get_memorial_day_date
from .weatherfetch import fetch_weather_to_csv

__all__ = [
    # Config and locations
    "BOULDER_CO",
    "Location",
    "WeatherConfig",
    # Core functionality
    "fetch_weather_to_csv",
    "get_date_range",
    "get_memorial_day_date",
    # Download functionality
    "download_api_bulk",
    "DownloadError",
    "DownloadResult",
]
