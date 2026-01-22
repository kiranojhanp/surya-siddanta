import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
"""
Tests for remaining uncovered functions to achieve 100% coverage.
"""

import pytest
from surya_siddhanta import (
    # Calendar functions
    is_adhimasa,
    # Mean motions
    mean_longitude,
    # Time functions
    gregorian_to_jdn,
    # Sun/Moon/Planets
    true_longitude_sun,
    true_longitude_moon,
    days_since_kali,
)
from surya_siddhanta.geometry.geodesy import (
    get_declination,
    get_day_length,
    get_ascensional_difference,
)
from surya_siddhanta.calendar.calendar import (
    get_solar_month_sign,
    get_paksha,
)
from surya_siddhanta.eclipses.eclipses import (
    get_orient_sine,
    get_meridian_sine,
    get_ecliptic_zenith_distance_sine,
    get_ecliptic_altitude_sine,
    get_lambana_parallax_longitude,
)
from surya_siddhanta.celestial.planets import Body
from datetime import datetime, timezone


def dt_to_ahargana(dt: datetime) -> float:
    """Convert datetime to ahargana (days since Kali Yuga epoch)."""
    jdn = gregorian_to_jdn(dt.year, dt.month, dt.day)
    ahargana = days_since_kali(jdn)
    return ahargana


class TestCalendarRemaining:
    """Test remaining calendar functions."""

    def test_is_adhimasa_logic(self):
        """Test Adhimasa (intercalary month) logic."""
        dt = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        result = is_adhimasa(ahargana)
        # Should return boolean
        assert isinstance(result, bool)

    def test_get_solar_month_sign_various(self):
        """Test solar month sign for different longitudes."""
        ahargana = dt_to_ahargana(datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc))
        month = get_solar_month_sign(ahargana)
        # Should return valid month 1-12
        assert 1 <= month <= 12

    def test_get_paksha_different_moon_phases(self):
        """Test paksha calculation."""
        dt = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        paksha = get_paksha(ahargana)
        # Should return non-empty string
        assert isinstance(paksha, str) and len(paksha) > 0


class TestGeodesyRemaining:
    """Test remaining geodesy functions."""

    def test_get_declination_various(self):
        """Test declination for various longitudes."""
        # Test different ecliptic longitudes
        for longitude in [0, 45, 90, 135, 180, 225, 270, 315]:
            declination = get_declination(longitude)
            # Declination should be between -24 and +24 degrees
            assert -25 <= declination <= 25

    def test_get_day_length_various(self):
        """Test day length for various latitudes and longitudes."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        sun_long = true_longitude_sun(ahargana)

        # Test different latitudes
        for latitude in [0, 15, 30, 45, 60]:
            day_length = get_day_length(sun_long, latitude)
            # Day length in Ghatis should be reasonable
            assert 0 <= day_length <= 60

    def test_get_ascensional_difference_various(self):
        """Test ascensional difference for various values."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        sun_long = true_longitude_sun(ahargana)
        declination = get_declination(sun_long)

        # Test different latitudes
        for latitude in [0, 15, 30, 45, 60]:
            cara = get_ascensional_difference(declination, latitude)
            # Cara should be reasonable (can be 0 at equator)
            assert isinstance(cara, (int, float))


class TestEclipsesRemaining:
    """Test remaining eclipse functions."""

    def test_get_orient_sine(self):
        """Test orient sine calculation."""
        result = get_orient_sine(0, 30, 30)
        # Result should be reasonable sine value
        assert isinstance(result, (int, float))

        result = get_orient_sine(90, 60, 45)
        assert isinstance(result, (int, float))

    def test_get_meridian_sine(self):
        """Test meridian sine calculation."""
        result = get_meridian_sine(0, 45)
        # Should be reasonable
        assert isinstance(result, (int, float))

        result = get_meridian_sine(90, 0)
        assert isinstance(result, (int, float))

    def test_get_ecliptic_zenith_distance_sine(self):
        """Test ecliptic zenith distance sine."""
        result = get_ecliptic_zenith_distance_sine(0, 0)
        # Should be reasonable
        assert isinstance(result, (int, float))

        result = get_ecliptic_zenith_distance_sine(30, 30)
        assert isinstance(result, (int, float))

    def test_get_ecliptic_altitude_sine(self):
        """Test ecliptic altitude sine."""
        result = get_ecliptic_altitude_sine(0)
        # Should be reasonable
        assert isinstance(result, (int, float))

        result = get_ecliptic_altitude_sine(50)
        assert isinstance(result, (int, float))

    def test_get_lambana_parallax_longitude(self):
        """Test parallax longitude calculation."""
        result = get_lambana_parallax_longitude(0, 90, 0, 0)
        # Should be reasonable
        assert isinstance(result, (int, float))

        result = get_lambana_parallax_longitude(30, 120, 30, 60)
        assert isinstance(result, (int, float))


class TestMeanMotionsRemaining:
    """Test remaining mean motion functions."""

    def test_mean_longitude_all_planets(self):
        """Test mean longitude for all planets."""
        ahargana = dt_to_ahargana(datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc))

        # Test all celestial bodies
        for body in [
            Body.SUN,
            Body.MOON,
            Body.MERCURY,
            Body.VENUS,
            Body.MARS,
            Body.JUPITER,
            Body.SATURN,
        ]:
            result = mean_longitude(body, ahargana)
            # Should return a longitude in degrees
            assert isinstance(result, (int, float))


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
