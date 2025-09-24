# RaceLib

Fetch historical weather data for race events. Example includes Bolder Boulder

## Quick Start

### Install and Run

```bash
# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone and run
git clone <repo-url>
cd racelib
uv sync --locked
uv run scripts/fetch_bolderboulder_weather.py
```

This creates a CSV file with Memorial Day weather data from 1979 to present for Boulder, CO.

## Data

Hourly weather data includes:
- Temperature (°F)  
- Humidity (%)
- Precipitation (inches)
- Cloud cover (%)

Data from [Open-Meteo](https://open-meteo.com/).
