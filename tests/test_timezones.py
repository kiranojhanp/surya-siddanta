"""
Tests for Timezone Support
===========================

Tests the new timezone-aware datetime conversion functions and time-of-day
precision in calculations.
"""

import pytest
from datetime import datetime, timezone, timedelta

from surya_siddhanta.time.conversions import (
    gregorian_to_jdn,
    days_since_kali,
    datetime_to_ahargana,
)
from surya_siddhanta.time.timezones import (
    get_timezone_offset_hours,
    localize_datetime,
    datetime_to_utc,
    create_fixed_offset_timezone,
    INDIAN_STANDARD_TIME,
)
from surya_siddhanta.geography.location import get_location_by_name
from surya_siddhanta.astrology.lagna import get_local_sidereal_time, get_lagna


class TestGregorianToJDNWithTime:
    """Test the enhanced gregorian_to_jdn function with time support."""

    def test_date_only_defaults_to_noon_utc(self):
        """Test that date-only input defaults to noon UTC (backward compatibility)."""
        jdn = gregorian_to_jdn(2024, 1, 15)
        # JDN for 2024-01-15 12:00 UTC should be a specific value
        # We just check it's a reasonable value
        assert jdn > 2460000  # Reasonable range for 2024
        assert jdn < 2470000

    def test_date_with_time_utc(self):
        """Test date and time in UTC."""
        jdn_noon = gregorian_to_jdn(2024, 1, 15, 12, 0, 0, 0.0)
        jdn_midnight = gregorian_to_jdn(2024, 1, 15, 0, 0, 0, 0.0)

        # Difference should be 0.5 days (12 hours)
        assert abs((jdn_noon - jdn_midnight) - 0.5) < 0.001

    def test_date_with_time_ist(self):
        """Test date and time with IST timezone (+5:30)."""
        # 14:30 IST should be 09:00 UTC
        jdn_ist = gregorian_to_jdn(2024, 1, 15, 14, 30, 0, timezone_offset=5.5)
        jdn_utc = gregorian_to_jdn(2024, 1, 15, 9, 0, 0, timezone_offset=0.0)

        # Should be the same
        assert abs(jdn_ist - jdn_utc) < 0.001

    def test_timezone_boundary_crossing(self):
        """Test that timezone conversion handles day boundaries correctly."""
        # 02:00 IST (UTC+5:30) should be 20:30 previous day UTC
        jdn_ist = gregorian_to_jdn(2024, 1, 15, 2, 0, 0, timezone_offset=5.5)
        jdn_utc_prev_day = gregorian_to_jdn(2024, 1, 14, 20, 30, 0, timezone_offset=0.0)

        # Should be the same moment in time
        assert abs(jdn_ist - jdn_utc_prev_day) < 0.001

    def test_fractional_hours_in_ahargana(self):
        """Test that time-of-day is preserved in ahargana."""
        ahargana_noon = days_since_kali(gregorian_to_jdn(2024, 1, 15, 12, 0, 0))
        ahargana_midnight = days_since_kali(gregorian_to_jdn(2024, 1, 15, 0, 0, 0))

        # Difference should be exactly 0.5 days
        assert abs((ahargana_noon - ahargana_midnight) - 0.5) < 0.001


class TestDatetimeToAhargana:
    """Test the datetime_to_ahargana convenience function."""

    def test_timezone_aware_datetime(self):
        """Test with timezone-aware datetime object."""
        dt = datetime(2024, 1, 15, 14, 30, 0, tzinfo=INDIAN_STANDARD_TIME)
        ahargana = datetime_to_ahargana(dt)

        # Should produce a valid ahargana
        assert ahargana > 1800000  # Reasonable for year 2024

    def test_naive_datetime_with_timezone_name(self):
        """Test naive datetime with timezone name."""
        dt = datetime(2024, 1, 15, 14, 30, 0)
        ahargana = datetime_to_ahargana(dt, timezone_name="Asia/Kolkata")

        assert ahargana > 1800000

    def test_naive_datetime_with_location(self):
        """Test naive datetime with location object."""
        dt = datetime(2024, 1, 15, 14, 30, 0)
        mumbai = get_location_by_name("mumbai")
        ahargana = datetime_to_ahargana(dt, location=mumbai)

        assert ahargana > 1800000

    def test_naive_datetime_without_timezone_raises(self):
        """Test that naive datetime without timezone info raises ValueError."""
        dt = datetime(2024, 1, 15, 14, 30, 0)

        with pytest.raises(
            ValueError, match="requires either timezone_name or location"
        ):
            datetime_to_ahargana(dt)

    def test_consistency_between_methods(self):
        """Test that different input methods produce same result."""
        dt = datetime(2024, 1, 15, 14, 30, 0)

        # Method 1: Timezone-aware datetime
        dt_aware = dt.replace(tzinfo=INDIAN_STANDARD_TIME)
        ahargana1 = datetime_to_ahargana(dt_aware)

        # Method 2: Naive datetime with timezone name
        ahargana2 = datetime_to_ahargana(dt, timezone_name="Asia/Kolkata")

        # Method 3: Using gregorian_to_jdn directly
        jdn = gregorian_to_jdn(2024, 1, 15, 14, 30, 0, timezone_offset=5.5)
        ahargana3 = days_since_kali(jdn)

        # All should be the same
        assert abs(ahargana1 - ahargana2) < 0.001
        assert abs(ahargana1 - ahargana3) < 0.001


class TestLocalSiderealTimeWithTimeOfDay:
    """Test that LST calculation now uses actual time of day."""

    def test_lst_changes_with_time_of_day(self):
        """Test that LST is different for different times on the same day."""
        # Create ahargana for same day but different times
        ahargana_midnight = days_since_kali(gregorian_to_jdn(2024, 1, 15, 0, 0, 0))
        ahargana_noon = days_since_kali(gregorian_to_jdn(2024, 1, 15, 12, 0, 0))
        ahargana_evening = days_since_kali(gregorian_to_jdn(2024, 1, 15, 18, 0, 0))

        # Calculate LST for Ujjain (longitude 75.76°E)
        lst_midnight = get_local_sidereal_time(ahargana_midnight, 75.76)
        lst_noon = get_local_sidereal_time(ahargana_noon, 75.76)
        lst_evening = get_local_sidereal_time(ahargana_evening, 75.76)

        # LST should increase throughout the day
        # (accounting for 24-hour wraparound)
        assert lst_midnight != lst_noon
        assert lst_noon != lst_evening

        # The difference should be approximately the time difference
        # LST advances ~1 hour per solar hour
        # Between midnight and noon (12 hours), LST should advance ~12 hours
        lst_diff = (lst_noon - lst_midnight) % 24
        assert 11.5 < lst_diff < 12.5  # Allow some tolerance

    def test_lst_24_hour_cycle(self):
        """Test that LST completes a full cycle in ~24 hours."""
        ahargana_start = days_since_kali(gregorian_to_jdn(2024, 1, 15, 0, 0, 0))
        ahargana_end = days_since_kali(gregorian_to_jdn(2024, 1, 16, 0, 0, 0))

        lst_start = get_local_sidereal_time(ahargana_start, 75.76)
        lst_end = get_local_sidereal_time(ahargana_end, 75.76)

        # After 24 solar hours, LST should advance by ~24.07 hours
        # (wrapping around to nearly the same value)
        lst_diff = abs((lst_end - lst_start) % 24)

        # Should be close to 0 or 24 (within ~4 minutes = 0.07 hours)
        assert lst_diff < 0.1 or lst_diff > 23.9


class TestLagnaWithTimeOfDay:
    """Test that Lagna calculations now work with specific times."""

    def test_lagna_changes_with_time(self):
        """Test that Lagna changes throughout the day."""
        # Lagna should change approximately every 2 hours
        delhi_lat, delhi_lon = 28.61, 77.21

        # Morning
        ahargana_6am = days_since_kali(gregorian_to_jdn(2024, 1, 15, 6, 0, 0, 5.5))
        lagna_6am = get_lagna(ahargana_6am, delhi_lat, delhi_lon)

        # Afternoon
        ahargana_2pm = days_since_kali(gregorian_to_jdn(2024, 1, 15, 14, 0, 0, 5.5))
        lagna_2pm = get_lagna(ahargana_2pm, delhi_lat, delhi_lon)

        # Evening
        ahargana_10pm = days_since_kali(gregorian_to_jdn(2024, 1, 15, 22, 0, 0, 5.5))
        lagna_10pm = get_lagna(ahargana_10pm, delhi_lat, delhi_lon)

        # Lagnas should be different (8 hours apart means ~4 sign changes)
        assert (
            lagna_6am.rashi_index != lagna_2pm.rashi_index
            or abs(lagna_6am.degree_in_rashi - lagna_2pm.degree_in_rashi) > 5
        )

        assert (
            lagna_2pm.rashi_index != lagna_10pm.rashi_index
            or abs(lagna_2pm.degree_in_rashi - lagna_10pm.degree_in_rashi) > 5
        )

    def test_lagna_advances_correctly(self):
        """Test that Lagna advances in the correct direction."""
        delhi_lat, delhi_lon = 28.61, 77.21

        ahargana_noon = days_since_kali(gregorian_to_jdn(2024, 1, 15, 12, 0, 0, 5.5))
        ahargana_3pm = days_since_kali(gregorian_to_jdn(2024, 1, 15, 15, 0, 0, 5.5))

        lagna_noon = get_lagna(ahargana_noon, delhi_lat, delhi_lon)
        lagna_3pm = get_lagna(ahargana_3pm, delhi_lat, delhi_lon)

        # LST and Lagna should advance
        # The absolute degree should increase (accounting for wraparound)
        # Over 3 hours, Lagna should advance by ~45° (3 hours * 15°/hour)
        degree_diff = (lagna_3pm.absolute_degree - lagna_noon.absolute_degree) % 360

        # Should be roughly 45° ± 10° (allowing for calculation variations)
        assert 35 < degree_diff < 55


class TestTimezoneUtilities:
    """Test the timezone utility functions."""

    def test_get_timezone_offset_hours(self):
        """Test getting timezone offset for a datetime."""
        try:
            dt = datetime(2024, 1, 15, 12, 0, 0)
            offset = get_timezone_offset_hours(dt, "Asia/Kolkata")
            assert offset == 5.5
        except ValueError:
            # If timezone support not available, skip this test
            pytest.skip("Timezone support not available (need Python 3.9+ or pytz)")

    def test_create_fixed_offset_timezone(self):
        """Test creating fixed offset timezone."""
        ist = create_fixed_offset_timezone(5.5)
        dt = datetime(2024, 1, 15, 14, 30, 0, tzinfo=ist)

        offset = dt.utcoffset()
        assert offset is not None
        assert offset.total_seconds() / 3600 == 5.5

    def test_predefined_timezones(self):
        """Test predefined timezone constants."""
        dt = datetime(2024, 1, 15, 14, 30, 0, tzinfo=INDIAN_STANDARD_TIME)
        offset = dt.utcoffset()
        assert offset is not None
        assert offset.total_seconds() / 3600 == 5.5


class TestLocationTimezoneNames:
    """Test that locations now have timezone names."""

    def test_location_has_timezone_name(self):
        """Test that predefined locations have timezone_name."""
        mumbai = get_location_by_name("mumbai")
        assert mumbai.timezone_name == "Asia/Kolkata"
        assert mumbai.timezone_offset == 5.5

    def test_kathmandu_different_timezone(self):
        """Test that Kathmandu has its own timezone."""
        kathmandu = get_location_by_name("kathmandu")
        assert kathmandu.timezone_name == "Asia/Kathmandu"
        assert kathmandu.timezone_offset == 5.75


class TestBackwardCompatibility:
    """Test that existing code still works without timezone parameters."""

    def test_old_gregorian_to_jdn_still_works(self):
        """Test that calling gregorian_to_jdn with just date still works."""
        jdn1 = gregorian_to_jdn(2024, 1, 15)
        jdn2 = gregorian_to_jdn(2024, 1, 16)

        # Should be 1 day apart
        assert abs((jdn2 - jdn1) - 1.0) < 0.001

    def test_old_location_without_timezone_name(self):
        """Test that locations without timezone_name still work."""
        from surya_siddhanta.geography.location import Location

        old_location = Location(
            name="Test City", latitude=20.0, longitude=75.0, timezone_offset=5.5
        )

        # Should work fine, just without timezone_name
        assert old_location.name == "Test City"
        assert old_location.timezone_offset == 5.5
        assert old_location.timezone_name is None


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
