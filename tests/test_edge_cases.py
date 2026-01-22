import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
"""
Final tests to reach 100% coverage - tests edge cases and error conditions.
"""

import pytest
from surya_siddhanta import (
    # Calendar
    get_season,
    get_ayananta,
    # Geodesy
    get_lagna,
    # Eclipse
    get_eclipse_half_time,
    get_contact_time,
    get_eclipse_path_width,
    # Time
    gregorian_to_jdn,
    # Planets
    is_retrograde,
)
from surya_siddhanta.celestial.planets import Body
from datetime import datetime, timezone


def dt_to_ahargana(dt: datetime) -> float:
    """Convert datetime to ahargana (days since Kali Yuga epoch)."""
    jdn = gregorian_to_jdn(dt.year, dt.month, dt.day)
    from surya_siddhanta import days_since_kali

    return days_since_kali(jdn)


class TestEdgeCases:
    """Test edge cases and specific code paths."""

    def test_season_return_value(self):
        """Test get_season returns string."""
        ahargana = dt_to_ahargana(datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc))
        result = get_season(ahargana)
        # Should return a string (season name)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_ayana_return_value(self):
        """Test get_ayananta returns string."""
        ahargana = dt_to_ahargana(datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc))
        result = get_ayananta(ahargana)
        # Should return a string (ayana name)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_lagna_return_value(self):
        """Test get_lagna returns float."""
        ahargana = dt_to_ahargana(datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc))
        result = get_lagna(ahargana, 28.61)
        # Should return a numeric value (longitude)
        assert isinstance(result, (int, float))

    def test_eclipse_half_time_numeric(self):
        """Test eclipse half time returns numeric."""
        result = get_eclipse_half_time(50, 2.5)
        assert isinstance(result, (int, float))
        assert result > 0

    def test_contact_time_numeric(self):
        """Test contact time returns numeric."""
        result = get_contact_time(1000.0, 2.5)
        assert isinstance(result, (int, float))

    def test_eclipse_path_width_numeric(self):
        """Test eclipse path width returns numeric."""
        result = get_eclipse_path_width(30, 32, 2000)
        assert isinstance(result, (int, float))

    def test_eclipse_path_width_three_args(self):
        """Test eclipse path width with 3 arguments."""
        result = get_eclipse_path_width(30, 32, 2000)
        assert isinstance(result, (int, float))

    def test_gregorian_to_jdn_february_non_leap(self):
        """Test Feb 28 in non-leap year."""
        jdn = gregorian_to_jdn(2023, 2, 28)
        assert jdn > 0

    def test_gregorian_to_jdn_february_leap(self):
        """Test Feb 28 in leap year."""
        jdn = gregorian_to_jdn(2024, 2, 28)
        assert jdn > 0

    def test_gregorian_to_jdn_february_29_non_leap(self):
        """Test Feb 29 in non-leap year returns a valid JDN (no error)."""
        jdn = gregorian_to_jdn(2023, 2, 29)
        # Should return a valid JDN, not raise error
        assert jdn > 0

    def test_gregorian_to_jdn_february_29_leap(self):
        """Test Feb 29 in leap year."""
        jdn = gregorian_to_jdn(2024, 2, 29)
        assert jdn > 0

    def test_gregorian_to_jdn_month_31(self):
        """Test months with 31 days."""
        for month in [1, 3, 5, 7, 8, 10, 12]:
            jdn = gregorian_to_jdn(2024, month, 31)
            assert jdn > 0

    def test_gregorian_to_jdn_month_30(self):
        """Test months with 30 days."""
        for month in [4, 6, 9, 11]:
            jdn = gregorian_to_jdn(2024, month, 30)
            assert jdn > 0

    def test_gregorian_to_jdn_february_edge_dates(self):
        """Test Feb edge dates (10-14 range in code)."""
        # Test Feb 10-14 in different years to trigger code path
        for day in [10, 11, 12, 13, 14]:
            jdn = gregorian_to_jdn(2024, 2, day)
            assert jdn > 0

    def test_retrograde_venus(self):
        """Test retrograde detection for Venus."""
        ahargana = dt_to_ahargana(datetime(2024, 7, 20, 12, 0, 0, tzinfo=timezone.utc))
        result = is_retrograde(Body.VENUS, ahargana)
        # Should return boolean
        assert isinstance(result, bool)

    def test_retrograde_mercury(self):
        """Test retrograde detection for Mercury."""
        ahargana = dt_to_ahargana(datetime(2024, 4, 5, 12, 0, 0, tzinfo=timezone.utc))
        result = is_retrograde(Body.MERCURY, ahargana)
        # Should return boolean
        assert isinstance(result, bool)

    def test_retrograde_mars(self):
        """Test retrograde detection for Mars."""
        ahargana = dt_to_ahargana(datetime(2024, 10, 30, 12, 0, 0, tzinfo=timezone.utc))
        result = is_retrograde(Body.MARS, ahargana)
        # Should return boolean
        assert isinstance(result, bool)

    def test_retrograde_jupiter(self):
        """Test retrograde detection for Jupiter."""
        ahargana = dt_to_ahargana(datetime(2024, 1, 1, 12, 0, 0, tzinfo=timezone.utc))
        result = is_retrograde(Body.JUPITER, ahargana)
        # Should return boolean
        assert isinstance(result, bool)

    def test_retrograde_saturn(self):
        """Test retrograde detection for Saturn."""
        ahargana = dt_to_ahargana(datetime(2024, 12, 1, 12, 0, 0, tzinfo=timezone.utc))
        result = is_retrograde(Body.SATURN, ahargana)
        # Should return boolean
        assert isinstance(result, bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
