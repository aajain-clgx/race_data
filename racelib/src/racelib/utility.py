import datetime
from typing import Optional


def get_memorial_day_date(year: int) -> datetime.date:
    """
    Computes Memorial Day date for a given year (last Monday of May).

    Args:
        year: Input year (must be > 0)

    Returns:
        The Memorial Day date for the specified year

    Raises:
        ValueError: If year is invalid

    Examples:
        >>> get_memorial_day_date(2024)
        datetime.date(2024, 5, 27)
        >>> get_memorial_day_date(2025)
        datetime.date(2025, 5, 26)
    """
    if year <= 0:
        raise ValueError(f"Invalid year: {year}. Year must be positive.")

    try:
        last_day_of_may = datetime.date(day=31, year=year, month=5)
    except ValueError as e:
        raise ValueError(f"Invalid year: {year}") from e

    weekday = last_day_of_may.weekday()  # Monday = 0, Sunday = 6
    days_to_subtract = weekday  # This gives us the last Monday
    memorial_day = last_day_of_may - datetime.timedelta(days=days_to_subtract)
    return memorial_day


def get_date_range(
    start_year: int, end_year: Optional[int] = None
) -> list[datetime.date]:
    """
    Get Memorial Day dates for a range of years.

    Args:
        start_year: Starting year (inclusive)
        end_year: Ending year (inclusive). If None, uses current year.

    Returns:
        List of Memorial Day dates

    Raises:
        ValueError: If year range is invalid
    """
    if end_year is None:
        end_year = datetime.date.today().year

    if start_year > end_year:
        raise ValueError(
            f"start_year ({start_year}) cannot be greater than end_year ({end_year})"
        )

    return [get_memorial_day_date(year) for year in range(start_year, end_year + 1)]
