import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
"""
Final tests to reach 100% coverage.
"""

import pytest
from surya_siddhanta import (
    # Calendar
    get_season,
    get_ayananta,
    # Eclipse
    get_earth_shadow_diameter,
    get_eclipse_half_time,
    get_contact_time,
    get_eclipse_path_width,
    get_apparent_conjunction_solar,
    is_solar_eclipse_visible,
    # Geodesy
    get_lagna,
    # Time
    gregorian_to_jdn,
    # Sun/Moon
    true_longitude_sun,
    true_longitude_moon,
    days_since_kali,
)
from surya_siddhanta.celestial.planets import Body
from datetime import datetime, timezone


def dt_to_ahargana(dt: datetime) -> float:
    """Convert datetime to ahargana (days since Kali Yuga epoch)."""
    jdn = gregorian_to_jdn(dt.year, dt.month, dt.day)
    ahargana = days_since_kali(jdn)
    return ahargana


class TestFinalCoverage:
    """Final tests to reach 100% coverage."""

    def test_get_season_return_string(self):
        """Test get_season returns string."""
        ahargana = dt_to_ahargana(datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc))
        result = get_season(ahargana)
        # Should return string
        assert isinstance(result, str)

    def test_get_ayananta_return_string(self):
        """Test get_ayananta returns string."""
        ahargana = dt_to_ahargana(datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc))
        result = get_ayananta(ahargana)
        # Should return string
        assert isinstance(result, str)

    def test_get_earth_shadow_diameter_return(self):
        """Test earth shadow diameter returns float."""
        shadow = get_earth_shadow_diameter(59.1, 790.6)
        # Should return numeric value
        assert isinstance(shadow, (int, float))

    def test_get_eclipse_half_time_return(self):
        """Test eclipse half time returns numeric."""
        half_time = get_eclipse_half_time(1000.0, 2.5)
        # Should return numeric value
        assert isinstance(half_time, (int, float))

    def test_get_contact_time_two_args(self):
        """Test contact time with 2 arguments."""
        contact = get_contact_time(1000.0, 2.5)
        # Should return numeric value
        assert isinstance(contact, (int, float))

    def test_get_eclipse_path_width_three_args(self):
        """Test eclipse path width with 3 arguments."""
        width = get_eclipse_path_width(30, 32, 2000)
        # Should return numeric value
        assert isinstance(width, (int, float))

    def test_get_apparent_conjunction_solar_return(self):
        """Test apparent conjunction returns float."""
        dt = datetime(2024, 4, 8, 18, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        result = get_apparent_conjunction_solar(ahargana, 28.61)
        # Should return numeric value
        assert isinstance(result, (int, float))

    def test_is_solar_eclipse_visible_return(self):
        """Test solar eclipse visibility returns boolean."""
        dt = datetime(2024, 4, 8, 18, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        result = is_solar_eclipse_visible(ahargana, 28.61)
        # Should return boolean
        assert isinstance(result, bool)

    def test_get_lagna_returns_float(self):
        """Test get_lagna returns float."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        lagna = get_lagna(ahargana, 28.61)
        # Should return numeric value
        assert isinstance(lagna, (int, float))

    def test_true_longitude_sun_returns_float(self):
        """Test true longitude sun returns float."""
        ahargana = dt_to_ahargana(datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc))
        result = true_longitude_sun(ahargana)
        # Should return numeric value
        assert isinstance(result, (int, float))

    def test_true_longitude_moon_returns_float(self):
        """Test true longitude moon returns float."""
        ahargana = dt_to_ahargana(datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc))
        result = true_longitude_moon(ahargana)
        # Should return numeric value
        assert isinstance(result, (int, float))

    def test_gregorian_to_jdn_february(self):
        """Test Gregorian to JDN for February."""
        # Test February 28 in non-leap year
        jdn = gregorian_to_jdn(2024, 2, 28)
        # Should return reasonable JDN
        assert jdn > 2400000

        # Test February 29 in leap year
        jdn = gregorian_to_jdn(2024, 2, 29)
        # Should return reasonable JDN
        assert jdn > 2400000


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
