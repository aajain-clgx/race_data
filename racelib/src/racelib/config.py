"""Configuration management for racelib."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class WeatherConfig:
    """Configuration for weather data fetching."""

    # API Configuration
    base_url: str = "https://archive-api.open-meteo.com/v1/archive"
    temperature_unit: str = "fahrenheit"
    wind_speed_unit: str = "mph"
    precipitation_unit: str = "inch"

    # Default weather parameters to fetch
    hourly_params: list[str] = None

    def __post_init__(self):
        """Set default hourly parameters if not provided."""
        if self.hourly_params is None:
            self.hourly_params = [
                "temperature_2m",
                "relative_humidity_2m",
                "precipitation",
                "cloud_cover",
            ]


@dataclass
class Location:
    """Represents a geographic location."""

    name: str
    latitude: float
    longitude: float
    timezone: Optional[str] = None

    def __post_init__(self):
        """Validate coordinates."""
        if not (-90 <= self.latitude <= 90):
            raise ValueError(
                f"Invalid latitude: {self.latitude}. Must be between -90 and 90."
            )

        if not (-180 <= self.longitude <= 180):
            raise ValueError(
                f"Invalid longitude: {self.longitude}. Must be between -180 and 180."
            )


# Predefined locations for common race venues
BOULDER_CO = Location("Boulder, CO", 40.0096624, -105.266836, "America/Denver")

# Dictionary for easy lookup of predefined locations
RACE_LOCATIONS = {
    "boulder": BOULDER_CO,
}
