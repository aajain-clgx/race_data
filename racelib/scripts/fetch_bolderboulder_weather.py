import asyncio
import datetime
from pathlib import Path
from typing import Optional, Union

from racelib import (
    BOULDER_CO,
    Location,
    downloaders,
    fetch_weather_to_csv,
    get_date_range,
)

# Configuration constants
DEFAULT_START_YEAR = 1979


async def fetch_memorial_day_weather(
    start_year: int = DEFAULT_START_YEAR,
    end_year: Optional[int] = None,
    location: Union[Location, str] = BOULDER_CO,
    output_dir: str = ".",
    output_filename: Optional[str] = None,
) -> bool:
    """
    Fetch historical weather data for Memorial Day from start_year to end_year.

    Args:
        start_year: Starting year for data collection
        end_year: Ending year for data collection (defaults to current year)
        location: Location object or predefined location name (e.g., 'boulder', 'boston')
        output_dir: Directory to save the CSV file
        output_filename: Custom filename for output CSV

    Returns:
        True if successful, False otherwise
    """
    if end_year is None:
        end_year = datetime.date.today().year

    print(f"🏃 Fetching Memorial Day weather data from {start_year} to {end_year}")
    print(f"📍 Location: {location.name} ({location.latitude}, {location.longitude})")

    try:
        memorial_day_dates = get_date_range(start_year, end_year)
        print(f"📅 Found {len(memorial_day_dates)} Memorial Day dates")

        if output_filename is None:
            # Create a clean filename from location name
            location_clean = location.name.lower().replace(" ", "_").replace(",", "")
            output_filename = f"memorial_day_weather_{location_clean}_{start_year}_{end_year}.csv"

        output_path = Path(output_dir) / output_filename
        await fetch_weather_to_csv(
            dates=memorial_day_dates,
            location=location,
            output_csv=str(output_path),
        )

        print(f"✅ Successfully fetched and saved weather data to {output_path}")
        return True

    except downloaders.DownloadError as e:
        print(f"❌ Error fetching weather data: {e}")
        if e.details:
            print("💥 Failure details:")
            for failure in e.details:
                print(f"   • Input: {failure['input']}")
                print(f"   • Error: {failure['error']}")
        return False

    except (ValueError, OSError) as e:
        print(f"⚠️  Configuration or file error: {e}")
        return False

    except Exception as e:
        print(f"💥 Unexpected error: {e}")
        return False


async def main():
    """
    Main function to execute the weather fetching script.
    """

    success = await fetch_memorial_day_weather()

    if not success:
        print("💀 Failed to fetch weather data")
        exit(1)


if __name__ == "__main__":
    asyncio.run(main())
