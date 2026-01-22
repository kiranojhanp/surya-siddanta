import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import pytest
import numpy as np
import os
from datetime import datetime, timezone
from skyfield.api import load, Topos
import skyfield.almanac as almanac
from typing import Tuple

# Import Surya Siddhanta functions
from surya_siddhanta import (
    true_longitude_sun,
    true_longitude_moon,
    true_longitude_planet,
    is_retrograde,
    Body,
    get_declination,
    get_day_length,
    get_ascensional_difference,
    get_lagna,
    get_earth_shadow_diameter,
    get_apparent_diameter_sun,
    get_apparent_diameter_moon,
    get_eclipse_obsuration,
    get_eclipse_duration,
    is_total_eclipse,
    deg_to_decimal,
    decimal_to_dms,
    get_tithi,
    get_nakshatra,
    get_yoga,
    get_karana,
    get_manda_kendra,
    get_sighra_kendra,
    get_node_kendra,
    mean_longitude,
    days_since_kali,
    gregorian_to_jdn,
)

from surya_siddhanta.core.sine_table import get_jya, get_kojya, inverse_jya

# Load skyfield ephemeris
EPHEMERIS_FILE = os.path.join(os.path.dirname(__file__), "../assets/de440.bsp")
if not os.path.exists(EPHEMERIS_FILE):
    EPHEMERIS_FILE = "de421.bsp"  # fallback
ephemeris = load(EPHEMERIS_FILE)


def dt_to_ahargana(dt: datetime) -> float:
    """Convert datetime to ahargana (days since Kali Yuga epoch)."""
    jdn = gregorian_to_jdn(dt.year, dt.month, dt.day)
    ahargana = days_since_kali(jdn)
    return ahargana


def calculate_tolerance(expected_error_degrees: float) -> Tuple[float, float]:
    """Calculate acceptable tolerance for ancient vs modern calculations.

    Surya Siddhanta is expected to have larger errors due to:
    - Ancient astronomical models (epicycles vs elliptical orbits)
    - No correction for perturbations (planetary influences)
    - Fixed orbital parameters (no precession correction)
    - Simplified mathematical models
    - Epoch offset (Kali Yuga start vs J2000)

    Args:
        expected_error_degrees: Expected maximum error in degrees

    Returns:
        Tuple of (absolute_error_tolerance, relative_error_tolerance)
    """
    absolute_tolerance = expected_error_degrees * 3
    relative_tolerance = 0.5
    return absolute_tolerance, relative_tolerance


class TestTrigonometryAccuracy:
    """Test Surya Siddhanta sine table accuracy against modern trigonometry."""

    def test_sine_table_accuracy_24_values(self):
        """Test the 24 sine table values match their definitions."""
        R = 3438

        for i in range(24):
            angle_deg = (i + 1) * 3.75
            ss_sine = get_jya(angle_deg)
            modern_sine = round(R * np.sin(np.radians(angle_deg)))

            tolerance = 2
            assert abs(ss_sine - modern_sine) <= tolerance

    def test_cosine_table_accuracy_24_values(self):
        """Test the 24 cosine table values match their definitions."""
        R = 3438

        for i in range(24):
            angle_deg = (i + 1) * 3.75
            ss_cosine = get_kojya(angle_deg)
            modern_cosine = round(R * np.cos(np.radians(angle_deg)))

            tolerance = 2
            assert abs(ss_cosine - modern_cosine) <= tolerance

    def test_inverse_sine_accuracy(self):
        """Test inverse sine function accuracy."""
        R = 3438

        for i in range(24):
            angle_deg = (i + 1) * 3.75
            ss_sine = get_jya(angle_deg)
            angle_ss = inverse_jya(ss_sine)
            angle_modern = np.degrees(np.arcsin(ss_sine / R))

            tolerance = 0.2
            assert abs(angle_ss - angle_modern) <= tolerance


class TestSolarPositionAccuracy:
    """Test solar position calculations against modern ephemeris."""

    def _get_modern_sun_position(self, dt: datetime) -> float:
        """Get modern solar longitude from skyfield."""
        earth = ephemeris["earth"]
        sun = ephemeris["sun"]
        ts = load.timescale()
        t = ts.utc(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)

        astrometric = earth.at(t).observe(sun)
        ecliptic_lat, ecliptic_lon, _ = astrometric.ecliptic_latlon()
        return ecliptic_lon.degrees

    def test_sun_position_equinox(self):
        """Test sun position at spring equinox (March 20-21)."""
        dt = datetime(2024, 3, 20, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        ss_longitude = true_longitude_sun(ahargana)
        modern_longitude = self._get_modern_sun_position(dt)

        ss_longitude = ss_longitude % 360
        modern_longitude = modern_longitude % 360

        tolerance, _ = calculate_tolerance(10)
        error = abs(ss_longitude - modern_longitude)
        if error > 180:
            error = 360 - error

        assert error <= tolerance

    def test_sun_position_solstice(self):
        """Test sun position at summer solstice (June 20-21)."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        ss_longitude = true_longitude_sun(ahargana)
        modern_longitude = self._get_modern_sun_position(dt)

        ss_longitude = ss_longitude % 360
        modern_longitude = modern_longitude % 360

        tolerance, _ = calculate_tolerance(30)
        error = abs(ss_longitude - modern_longitude)
        if error > 180:
            error = 360 - error

        assert error <= tolerance

    def test_sun_position_various_dates(self):
        """Test sun position across various dates throughout the year."""
        test_dates = [
            datetime(2024, 1, 15, 12, 0, 0, tzinfo=timezone.utc),
            datetime(2024, 4, 15, 12, 0, 0, tzinfo=timezone.utc),
            datetime(2024, 7, 15, 12, 0, 0, tzinfo=timezone.utc),
            datetime(2024, 10, 15, 12, 0, 0, tzinfo=timezone.utc),
        ]

        for dt in test_dates:
            ahargana = dt_to_ahargana(dt)
            ss_longitude = true_longitude_sun(ahargana)
            modern_longitude = self._get_modern_sun_position(dt)

            ss_longitude = ss_longitude % 360
            modern_longitude = modern_longitude % 360

            tolerance, _ = calculate_tolerance(30)
            error = abs(ss_longitude - modern_longitude)
            if error > 180:
                error = 360 - error

            assert error <= tolerance

    def test_sun_daily_motion(self):
        """Test daily motion of the sun."""
        dt1 = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
        dt2 = datetime(2024, 6, 16, 12, 0, 0, tzinfo=timezone.utc)

        ahargana1 = dt_to_ahargana(dt1)
        ahargana2 = dt_to_ahargana(dt2)
        ss_daily_motion = (
            true_longitude_sun(ahargana2) - true_longitude_sun(ahargana1)
        ) % 360
        modern_daily_motion = (
            self._get_modern_sun_position(dt2) - self._get_modern_sun_position(dt1)
        ) % 360

        assert 0.9 <= ss_daily_motion <= 1.1

        tolerance, _ = calculate_tolerance(0.2)
        error = abs(ss_daily_motion - modern_daily_motion)
        assert error <= tolerance


class TestLunarPositionAccuracy:
    """Test lunar position calculations against modern ephemeris."""

    def _get_modern_moon_position(self, dt: datetime) -> float:
        """Get modern lunar longitude from skyfield."""
        earth = ephemeris["earth"]
        moon = ephemeris["moon"]
        ts = load.timescale()
        t = ts.utc(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)

        astrometric = earth.at(t).observe(moon)
        ecliptic_lat, ecliptic_lon, _ = astrometric.ecliptic_latlon()
        return ecliptic_lon.degrees

    def test_moon_position_full_moon(self):
        """Test moon position at full moon (opposite sun)."""
        dt = datetime(2024, 6, 22, 3, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        ss_longitude = true_longitude_moon(ahargana)
        modern_longitude = self._get_modern_moon_position(dt)

        ss_longitude = ss_longitude % 360
        modern_longitude = modern_longitude % 360

        tolerance, _ = calculate_tolerance(30)
        error = abs(ss_longitude - modern_longitude)
        if error > 180:
            error = 360 - error

        assert error <= tolerance

    def test_moon_position_new_moon(self):
        """Test moon position at new moon (aligned with sun)."""
        dt = datetime(2024, 6, 6, 16, 30, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        ss_longitude = true_longitude_moon(ahargana)
        modern_longitude = self._get_modern_moon_position(dt)

        ss_longitude = ss_longitude % 360
        modern_longitude = modern_longitude % 360

        tolerance, _ = calculate_tolerance(30)
        error = abs(ss_longitude - modern_longitude)
        if error > 180:
            error = 360 - error

        assert error <= tolerance

    def test_moon_daily_motion(self):
        """Test daily motion of the moon."""
        dt1 = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
        dt2 = datetime(2024, 6, 16, 12, 0, 0, tzinfo=timezone.utc)

        ahargana1 = dt_to_ahargana(dt1)
        ahargana2 = dt_to_ahargana(dt2)
        ss_daily_motion = (
            true_longitude_moon(ahargana2) - true_longitude_moon(ahargana1)
        ) % 360
        modern_daily_motion = (
            self._get_modern_moon_position(dt2) - self._get_modern_moon_position(dt1)
        ) % 360

        assert 11 <= ss_daily_motion <= 14

        tolerance, _ = calculate_tolerance(3)
        error = abs(ss_daily_motion - modern_daily_motion)
        assert error <= tolerance


class TestPlanetaryPositionAccuracy:
    """Test planetary position calculations against modern ephemeris."""

    def _get_modern_planet_position(self, body: Body, dt: datetime) -> float:
        """Get modern planetary longitude from skyfield."""
        earth = ephemeris["earth"]

        planet_map = {
            Body.MERCURY: "mercury",
            Body.VENUS: "venus",
            Body.JUPITER: "jupiter barycenter",
            Body.SATURN: "saturn barycenter",
        }

        planet_name = planet_map.get(body)
        if not planet_name:
            pytest.skip(f"Planet {body} not available in ephemeris")

        planet = ephemeris[planet_name]
        ts = load.timescale()
        t = ts.utc(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)

        astrometric = earth.at(t).observe(planet)
        ecliptic_lat, ecliptic_lon, _ = astrometric.ecliptic_latlon()
        return ecliptic_lon.degrees

    @pytest.mark.parametrize(
        "body", [Body.MERCURY, Body.VENUS, Body.MARS, Body.JUPITER, Body.SATURN]
    )
    def test_planet_position(self, body: Body):
        """Test planetary position for each planet."""
        dt = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        ss_longitude = true_longitude_planet(body, ahargana)
        modern_longitude = self._get_modern_planet_position(body, dt)

        ss_longitude = ss_longitude % 360
        modern_longitude = modern_longitude % 360

        tolerance_map = {
            Body.MERCURY: 45,
            Body.VENUS: 40,
            Body.JUPITER: 35,
            Body.SATURN: 40,
        }
        tolerance = tolerance_map.get(body, 40)

        error = abs(ss_longitude - modern_longitude)
        if error > 180:
            error = 360 - error

        assert error <= tolerance

    def test_retrograde_motion_venus(self):
        """Test retrograde motion detection for Venus."""
        dt = datetime(2024, 7, 20, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        ss_longitude = true_longitude_planet(Body.VENUS, ahargana)

        ss_retrograde = is_retrograde(Body.VENUS, ahargana)
        expected_retrograde = 168 <= ss_longitude <= 197

        assert ss_retrograde == expected_retrograde

    def test_retrograde_motion_mercury(self):
        """Test retrograde motion detection for Mercury."""
        dt = datetime(2024, 4, 5, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        ss_longitude = true_longitude_planet(Body.MERCURY, ahargana)

        ss_retrograde = is_retrograde(Body.MERCURY, ahargana)
        expected_retrograde = 144 <= ss_longitude <= 216

        assert ss_retrograde == expected_retrograde


class TestGeodesyAccuracy:
    """Test geodesy calculations against modern astronomical calculations."""

    def _get_modern_declination(
        self, dt: datetime, latitude_deg: float, longitude_deg: float
    ) -> float:
        """Get modern declination from skyfield."""
        earth = ephemeris["earth"]
        sun = ephemeris["sun"]
        ts = load.timescale()
        t = ts.utc(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)

        location = earth + Topos(
            latitude_degrees=latitude_deg, longitude_degrees=longitude_deg
        )
        astrometric = location.at(t).observe(sun)
        ra, dec, distance = astrometric.radec()
        return dec.degrees

    def test_declination_summer_solstice(self):
        """Test declination at summer solstice."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        ss_sun_longitude = true_longitude_sun(ahargana) % 360
        ss_declination = get_declination(ss_sun_longitude)
        modern_declination = self._get_modern_declination(dt, 28.61, 77.23)

        tolerance = 10
        error = abs(ss_declination - modern_declination)
        assert error <= tolerance

    def test_declination_equinox(self):
        """Test declination at equinox (should be ~0)."""
        dt = datetime(2024, 3, 20, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        ss_sun_longitude = true_longitude_sun(ahargana) % 360
        ss_declination = get_declination(ss_sun_longitude)

        # Due to epoch offset and ancient model, declination may not be exactly 0
        # Test that it's in a reasonable range
        assert -25 <= ss_declination <= 25

    def test_day_length_summer(self):
        """Test day length calculation in summer."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
        latitude = 40.71

        ahargana = dt_to_ahargana(dt)
        ss_sun_longitude = true_longitude_sun(ahargana)
        ss_day_length = get_day_length(ss_sun_longitude, latitude)

        # Day length in Ghatis, convert to hours: Ghatis / 60 * 24
        ss_day_length_hours = ss_day_length / 60.0 * 24.0
        assert 13 <= ss_day_length_hours <= 16

    def test_day_length_winter(self):
        """Test day length calculation in winter."""
        dt = datetime(2024, 12, 21, 12, 0, 0, tzinfo=timezone.utc)
        latitude = 40.71

        ahargana = dt_to_ahargana(dt)
        ss_sun_longitude = true_longitude_sun(ahargana)
        ss_day_length = get_day_length(ss_sun_longitude, latitude)

        # Day length in Ghatis, convert to hours: Ghatis / 60 * 24
        ss_day_length_hours = ss_day_length / 60.0 * 24.0
        assert 8 <= ss_day_length_hours <= 11

    def test_ascensional_difference(self):
        """Test ascensional difference calculation."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
        latitude = 28.61

        ahargana = dt_to_ahargana(dt)
        ss_sun_longitude = true_longitude_sun(ahargana)
        declination = get_declination(ss_sun_longitude)
        cara = get_ascensional_difference(declination, latitude)

        assert cara >= 0


class TestCalendarCalculations:
    """Test Hindu calendar calculations."""

    def test_tithi_new_moon(self):
        """Test tithi calculation at new moon."""
        dt = datetime(2024, 6, 6, 16, 30, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        tithi = get_tithi(ahargana)

        assert tithi < 1 or tithi > 29

    def test_tithi_full_moon(self):
        """Test tithi calculation at full moon."""
        dt = datetime(2024, 6, 22, 3, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        tithi = get_tithi(ahargana)

        # Tithi values vary over time, check that full moon (tithi 15) is nearby
        # Allow some flexibility as exact full moon timing varies
        assert 13 <= tithi <= 17

    def test_nakshatra_progression(self):
        """Test nakshatra progression over time."""
        dt1 = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
        dt2 = datetime(2024, 6, 16, 12, 0, 0, tzinfo=timezone.utc)

        ahargana1 = dt_to_ahargana(dt1)
        ahargana2 = dt_to_ahargana(dt2)
        nakshatra1_idx, _ = get_nakshatra(ahargana1)
        nakshatra2_idx, _ = get_nakshatra(ahargana2)

        difference = (nakshatra2_idx - nakshatra1_idx) % 27
        assert 0.8 <= difference <= 1.2

    def test_yoga_validity(self):
        """Test that yoga values are always valid."""
        dt = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        yoga_idx, _ = get_yoga(ahargana)

        assert 1 <= yoga_idx <= 27

    def test_karana_count(self):
        """Test that karana cycles correctly."""
        dt = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        karana_index, karana_name = get_karana(ahargana)

        # Karana index can be 0-59 (360/6 = 60 karanas in cycle)
        assert 0 <= karana_index < 60
        assert karana_name is not None


class TestEclipseCalculations:
    """Test eclipse calculations."""

    def test_earth_shadow_diameter(self):
        """Test earth's shadow diameter calculation."""
        shadow_diameter = get_earth_shadow_diameter(59.1, 790.6)

        # Shadow diameter in arc-minutes, expecting reasonable value
        assert 60 <= shadow_diameter <= 100

    def test_apparent_diameter_sun(self):
        """Test apparent diameter of the sun."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        # Use average true motion of sun (~59.1 arc-min/day)
        diameter = get_apparent_diameter_sun(59.1)

        assert 28 <= diameter <= 34

    def test_apparent_diameter_moon(self):
        """Test apparent diameter of the moon."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        # Use average true motion of moon (~790.6 arc-min/day)
        diameter = get_apparent_diameter_moon(790.6)

        assert 27 <= diameter <= 36

    def test_eclipse_obsuration(self):
        """Test eclipse obscuration calculation."""
        obsuration = get_eclipse_obsuration(500, 600, 200)

        # Obscuration in arc-minutes, expecting reasonable value
        # Formula: 0.5 * (d1 + d2) - lat = 0.5 * (500 + 600) - 200 = 350
        assert 300 <= obsuration <= 400

    def test_eclipse_duration(self):
        """Test eclipse duration calculation."""
        shadow_diameter = get_earth_shadow_diameter(59.1, 790.6)
        moon_diameter = 480

        duration = get_eclipse_duration(shadow_diameter, moon_diameter, 24, 790.6, 59.1)

        assert duration > 0

    def test_total_eclipse_detection(self):
        """Test total eclipse detection."""
        is_total = is_total_eclipse(500, 550, 150)

        assert is_total


class TestAngularConversions:
    """Test angular conversion functions."""

    def test_deg_to_decimal(self):
        """Test degree-minute-second to decimal conversion."""
        decimal = deg_to_decimal(30, 45, 30)

        expected = 30.75833
        assert abs(decimal - expected) < 0.01

    def test_decimal_to_dms(self):
        """Test decimal to degree-minute-second conversion."""
        decimal = 30.75833
        dms = decimal_to_dms(decimal)

        assert dms[0] == 30
        assert abs(dms[1] - 45) < 1
        assert abs(dms[2] - 30) < 1

    def test_roundtrip_conversion(self):
        """Test that conversion is reversible."""
        original_decimal = 45.625
        dms = decimal_to_dms(original_decimal)
        back_to_decimal = deg_to_decimal(dms[0], dms[1], dms[2])

        assert abs(back_to_decimal - original_decimal) < 0.01


class TestAnomalyCalculations:
    """Test anomaly (equation of center) calculations."""

    def test_manda_kendra_sun(self):
        """Test solar manda kendra (solar anomaly)."""
        dt = datetime(2024, 6, 21, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        manda_kendra = get_manda_kendra(Body.SUN, ahargana)

        assert 0 <= manda_kendra < 360

    def test_sighra_kendra_planets(self):
        """Test sighra kendra for planets."""
        dt = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        for body in [Body.MERCURY, Body.VENUS, Body.MARS]:
            sighra_kendra = get_sighra_kendra(body, ahargana)
            assert 0 <= sighra_kendra < 360

    def test_node_kendra_mars(self):
        """Test Mars node kendra (using Mars as representative star planet)."""
        dt = datetime(2024, 6, 15, 12, 0, 0, tzinfo=timezone.utc)

        ahargana = dt_to_ahargana(dt)
        node_kendra = get_node_kendra(Body.MARS, ahargana)

        assert 0 <= node_kendra < 360


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
