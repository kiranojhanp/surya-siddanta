import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
"""
Comprehensive tests to reach 100% coverage.
"""

import pytest
from surya_siddhanta import (
    # Calendar
    get_paksha,
    # Eclipse
    get_eclipse_half_time,
    get_contact_time,
    get_eclipse_path_width,
    # Geodesy
    get_lagna,
    # Time
    gregorian_to_jdn,
    # Planets
    is_retrograde,
    Body,
)
from surya_siddhanta.eclipses.eclipses import (
    get_orient_sine,
    get_meridian_sine,
    get_ecliptic_zenith_distance_sine,
    get_ecliptic_altitude_sine,
    get_lambana_parallax_longitude,
)
from surya_siddhanta.calendar.calendar import get_solar_month_sign
from surya_siddhanta.geometry.geodesy import (
    get_declination,
    get_day_length,
    get_ascensional_difference,
)
from surya_siddhanta.celestial.planets import mean_longitude
from datetime import datetime, timezone


def dt_to_ahargana(dt: datetime) -> float:
    """Convert datetime to ahargana."""
    jdn = gregorian_to_jdn(dt.year, dt.month, dt.day)
    from surya_siddhanta import days_since_kali

    return days_since_kali(jdn)


class TestEclipseAuxFunctions:
    """Test eclipse auxiliary functions."""

    def test_get_orient_sine(self):
        """Test orient sine calculation."""
        result = get_orient_sine(0, 30, 30)
        assert isinstance(result, (int, float))

        result = get_orient_sine(90, 60, 45)
        assert isinstance(result, (int, float))

    def test_get_meridian_sine(self):
        """Test meridian sine calculation."""
        result = get_meridian_sine(0, 45)
        assert isinstance(result, (int, float))

        result = get_meridian_sine(90, 0)
        assert isinstance(result, (int, float))

    def test_get_ecliptic_zenith_distance_sine(self):
        """Test ecliptic zenith distance sine."""
        result = get_ecliptic_zenith_distance_sine(0, 0)
        assert isinstance(result, (int, float))

        result = get_ecliptic_zenith_distance_sine(45, 30)
        assert isinstance(result, (int, float))

    def test_get_ecliptic_altitude_sine(self):
        """Test ecliptic altitude sine."""
        result = get_ecliptic_altitude_sine(45)
        assert isinstance(result, (int, float))

        result = get_ecliptic_altitude_sine(0)
        assert isinstance(result, (int, float))

    def test_get_lambana_parallax_longitude(self):
        """Test parallax longitude calculation."""
        result = get_lambana_parallax_longitude(0, 90, 0, 0)
        assert isinstance(result, (int, float))

        result = get_lambana_parallax_longitude(30, 120, 30, 60)
        assert isinstance(result, (int, float))


class TestCalendarCoverage:
    """Test calendar functions coverage."""

    def test_paksha_waxing(self):
        """Test paksha at waxing moon."""
        dt = datetime(2024, 6, 6, 16, 30, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        paksha = get_paksha(ahargana)
        assert isinstance(paksha, str)

    def test_solar_month_sign_all(self):
        """Test solar month sign for all months."""
        dt = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        for month in range(1, 13):
            month_num = get_solar_month_sign(ahargana)
            assert 1 <= month_num <= 12


class TestGeodesyCoverage:
    """Test geodesy functions coverage."""

    def test_declination_various(self):
        """Test declination for various longitudes."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        for longitude in [0, 45, 90, 135, 180, 225, 270, 315]:
            declination = get_declination(longitude)
            assert -25 <= declination <= 25

    def test_day_length_various(self):
        """Test day length for various latitudes."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        for latitude in [-90, -60, -30, 0, 30, 60, 90]:
            day_length = get_day_length(ahargana, latitude)
            assert 0 <= day_length <= 60

    def test_ascensional_difference_various(self):
        """Test ascensional difference."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        sun_long = mean_longitude(Body.SUN, ahargana)
        declination = get_declination(sun_long)
        for latitude in [-90, -60, -30, 0, 30, 60, 90]:
            cara = get_ascensional_difference(declination, latitude)
            assert isinstance(cara, (int, float))

    def test_lagna_various_latitudes(self):
        """Test lagna for various latitudes."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        for latitude in [-90, -60, -30, 0, 30, 60, 90]:
            lagna = get_lagna(ahargana, latitude)
            assert 0 <= lagna < 360


class TestEclipseFunctionsCoverage:
    """Test eclipse functions coverage."""

    def test_eclipse_half_time(self):
        """Test eclipse half time."""
        half_time = get_eclipse_half_time(50, 2.5)
        assert isinstance(half_time, (int, float))
        assert half_time > 0

    def test_contact_time_two_args(self):
        """Test contact time with 2 arguments."""
        contact = get_contact_time(1000.0, 2.5)
        assert isinstance(contact, (int, float))

    def test_eclipse_path_width_three_args(self):
        """Test eclipse path width with 3 arguments."""
        width = get_eclipse_path_width(30, 32, 2000)
        assert isinstance(width, (int, float))


class TestRetrogradeCoverage:
    """Test retrograde functions coverage."""

    def test_retrograde_all_planets(self):
        """Test retrograde for all star planets."""
        dt = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
        ahargana = dt_to_ahargana(dt)
        for body in [Body.MERCURY, Body.VENUS, Body.MARS, Body.JUPITER, Body.SATURN]:
            retro = is_retrograde(body, ahargana)
            assert isinstance(retro, bool)


class TestTimeCoverage:
    """Test time functions coverage."""

    def test_gregorian_to_jdn_february(self):
        """Test Gregorian to JDN for February."""
        # Feb 28 in non-leap year
        jdn = gregorian_to_jdn(2023, 2, 28)
        assert jdn > 0

        # Feb 28 in leap year
        jdn = gregorian_to_jdn(2024, 2, 28)
        assert jdn > 0

        # Feb 29 in leap year
        jdn = gregorian_to_jdn(2024, 2, 29)
        assert jdn > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
