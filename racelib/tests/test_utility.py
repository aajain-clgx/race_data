"""Tests for utility functions."""

import datetime

import pytest

from racelib.utility import get_date_range, get_memorial_day_date


class TestGetMemorialDayDate:
    """Test cases for get_memorial_day_date function."""

    def test_known_dates(self):
        """Test with known Memorial Day dates."""
        # Memorial Day dates for specific years (verified)
        known_dates = {
            2024: datetime.date(2024, 5, 27),  # Monday
            2025: datetime.date(2025, 5, 26),  # Monday
            2023: datetime.date(2023, 5, 29),  # Monday
            2022: datetime.date(2022, 5, 30),  # Monday
        }

        for year, expected_date in known_dates.items():
            result = get_memorial_day_date(year)
            assert result == expected_date
            assert result.weekday() == 0  # Monday = 0

    def test_invalid_year(self):
        """Test with invalid year values."""
        with pytest.raises(ValueError):
            get_memorial_day_date(0)

        with pytest.raises(ValueError):
            get_memorial_day_date(-1)

    def test_always_monday(self):
        """Test that result is always a Monday."""
        for year in range(2020, 2030):
            memorial_day = get_memorial_day_date(year)
            assert memorial_day.weekday() == 0  # Monday
            assert memorial_day.month == 5  # May

    def test_last_monday_of_may(self):
        """Test that result is the last Monday of May."""
        for year in range(2020, 2030):
            memorial_day = get_memorial_day_date(year)

            # Check it's in May
            assert memorial_day.month == 5

            # Check it's a Monday
            assert memorial_day.weekday() == 0

            # Check there's no Monday after it in May
            next_monday = memorial_day + datetime.timedelta(days=7)
            assert next_monday.month == 6  # Should be in June


class TestGetDateRange:
    """Test cases for get_date_range function."""

    def test_single_year(self):
        """Test with same start and end year."""
        dates = get_date_range(2024, 2024)
        assert len(dates) == 1
        assert dates[0] == get_memorial_day_date(2024)

    def test_multiple_years(self):
        """Test with multiple years."""
        dates = get_date_range(2022, 2024)
        assert len(dates) == 3
        assert dates[0] == get_memorial_day_date(2022)
        assert dates[1] == get_memorial_day_date(2023)
        assert dates[2] == get_memorial_day_date(2024)

    def test_default_end_year(self):
        """Test with default end year (current year)."""
        current_year = datetime.date.today().year
        dates = get_date_range(current_year)
        assert len(dates) == 1
        assert dates[0] == get_memorial_day_date(current_year)

    def test_invalid_range(self):
        """Test with invalid year ranges."""
        with pytest.raises(ValueError):
            get_date_range(2025, 2024)  # start > end

    def test_chronological_order(self):
        """Test that dates are in chronological order."""
        dates = get_date_range(2020, 2025)
        for i in range(1, len(dates)):
            assert dates[i] > dates[i - 1]
