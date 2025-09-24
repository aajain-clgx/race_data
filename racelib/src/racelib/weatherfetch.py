import datetime

import pandas as pd

from . import DownloadError, downloaders
from .config import Location, WeatherConfig


def _gen_api_params(
    location: Location,
    weather_config: WeatherConfig,
    date: datetime.date,
) -> dict:
    """
    Generates API parameters for a given date with configurable options.

    Args:
        location: Location object containing latitude, longitude, and timezone
        weather_config: WeatherConfig object with API configuration
        date: Date to fetch weather for
    Returns:
        Dictionary of API parameters
    """
    return {
        "latitude": location.latitude,
        "longitude": location.longitude,
        "start_date": date,
        "end_date": date,
        "hourly": ",".join(weather_config.hourly_params),
        "timezone": location.timezone,
        "temperature_unit": weather_config.temperature_unit,
        "wind_speed_unit": weather_config.wind_speed_unit,
        "precipitation_unit": weather_config.precipitation_unit,
    }


async def fetch_weather_to_csv(
    dates: list[datetime.date],
    location: Location,
    output_csv: str,
    weather_config: WeatherConfig = WeatherConfig(),
) -> pd.DataFrame:
    """
    Fetch historical weather data for specified dates and save to CSV.

    Args:
        dates: List of dates to fetch weather data for.
        location: Location object containing latitude, longitude, and timezone
        weather_config: WeatherConfig object with API configuration
        output_csv: Path to the output CSV file.

    Returns:
        A pandas DataFrame containing the fetched weather data.

    Raises:
        DownloadError: If any API requests fail.
        ValueError: If input parameters are invalid.
    """
    if not dates:
        raise ValueError("dates list cannot be empty")

    if not (-90 <= location.latitude <= 90):
        raise ValueError(
            f"Invalid latitude: {location.latitude}. Must be between -90 and 90."
        )

    if not (-180 <= location.longitude <= 180):
        raise ValueError(
            f"Invalid longitude: {location.longitude}. Must be between -180 and 180."
        )
    api_inputs = [
        _gen_api_params(
            location,
            weather_config,
            date,
        )
        for date in dates
    ]

    results = await downloaders.download_api_bulk(
        all_input_data=api_inputs,
        base_url=weather_config.base_url,
        method="GET",
        requests_per_second=3,
    )

    if len(results.failures) > 0:
        raise DownloadError(
            f"Failed to fetch data for {len(results.failures)} out of {len(dates)} dates.",
            results.failures,
        )

    api_outputs = results.successes
    frames = []
    for apiresult in api_outputs:
        try:
            # Turn the hourly dict into a DataFrame
            df = pd.DataFrame(apiresult["hourly"])
            df["time"] = pd.to_datetime(df["time"])
            df = df.set_index("time")
            frames.append(df)
        except (KeyError, ValueError) as e:
            raise DownloadError(f"Failed to parse API response: {e}")

    if not frames:
        raise DownloadError("No valid weather data retrieved")

    df = pd.concat(frames)
    df = df.sort_index()

    # Dump to CSV with error handling
    try:
        df.to_csv(output_csv)
    except (OSError, PermissionError) as e:
        raise DownloadError(f"Failed to write CSV file '{output_csv}': {e}")

    return df
