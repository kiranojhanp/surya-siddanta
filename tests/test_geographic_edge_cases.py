#!/usr/bin/env python3
"""
Tests for Geographic Edge Cases and Extreme Locations
======================================================

Rigorous tests for geographic location adjustments including extreme latitudes,
high altitudes, polar regions, southern hemisphere, and edge cases in
longitude correction calculations.

Reference: "The Calendars of India" by Vinod K. Mishra, Section 5.4
"""

import unittest
import sys
from math import isclose

# Add src to path for imports
sys.path.insert(0, "src")

from surya_siddhanta.geography.location import (
    Location,
    get_location_by_name,
    calculate_longitude_correction,
    adjust_ahargana_for_location,
    get_location_offset_info,
    UJJAIN,
)
from surya_siddhanta.astrology.lagna import (
    get_local_sidereal_time,
    get_lagna,
    get_lagna_rashi,
)
from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali


class TestGeographicLocations(unittest.TestCase):
    """
    Test suite for geographic location support.
    Tests all predefined locations and custom locations.
    """

    def setUp(self):
        """Set up test data."""
        self.ahargana_test = days_since_kali(gregorian_to_jdn(2024, 4, 15))

        # Predefined location names
        self.location_names = [
            "Ujjain",
            "Delhi",
            "Mumbai",
            "Kolkata",
            "Chennai",
            "Bangalore",
            "Hyderabad",
            "Ahmedabad",
            "Pune",
            "Jaipur",
            "Surat",
            "Varanasi",
            "Mathura",
            "Kurukshetra",
            "Kanchipuram",
            "Madurai",
            "Tirupati",
            "Kathmandu",
            "Colombo",
        ]

    def test_all_predefined_locations_exist(self):
        """Test that all predefined locations can be retrieved."""
        for name in self.location_names:
            location = get_location_by_name(name)
            self.assertIsNotNone(location, f"Location '{name}' should be predefined")
            self.assertIsInstance(location, Location)

    def test_location_data_validity(self):
        """Test that all predefined locations have valid coordinates."""
        for name in self.location_names:
            location = get_location_by_name(name)

            # Latitude: -90 to +90
            self.assertTrue(
                -90 <= location.latitude <= 90,
                f"{name}: Invalid latitude {location.latitude}",
            )

            # Longitude: -180 to +180
            self.assertTrue(
                -180 <= location.longitude <= 180,
                f"{name}: Invalid longitude {location.longitude}",
            )

            # Timezone: typically -12 to +14
            self.assertTrue(
                -12 <= location.timezone <= 14,
                f"{name}: Invalid timezone {location.timezone}",
            )

    def test_ujjain_reference_location(self):
        """Test that Ujjain is the reference location (zero correction)."""
        ujjain = get_location_by_name("Ujjain")

        # Ujjain coordinates should be close to reference
        self.assertTrue(
            isclose(ujjain.latitude, 23.18, abs_tol=0.1),
            f"Ujjain latitude should be ~23.18°N, got {ujjain.latitude}",
        )

        self.assertTrue(
            isclose(ujjain.longitude, 75.76, abs_tol=0.1),
            f"Ujjain longitude should be ~75.76°E, got {ujjain.longitude}",
        )

        # Longitude correction for Ujjain should be very small
        correction = calculate_longitude_correction(ujjain)
        self.assertTrue(
            abs(correction) < 0.01,
            f"Ujjain correction should be near 0, got {correction}",
        )

    def test_longitude_correction_formula(self):
        """Test that longitude correction follows 1° = 4 minutes rule."""
        # Create test locations at different longitudes
        test_locations = [
            Location(
                latitude=23.0, longitude=70.0, timezone=5.5
            ),  # 5.76° west of Ujjain
            Location(
                latitude=23.0, longitude=80.0, timezone=5.5
            ),  # 4.24° east of Ujjain
        ]

        for loc in test_locations:
            correction = calculate_longitude_correction(loc)

            # 1° longitude difference = 4 minutes = 4/1440 days
            expected_correction = (loc.longitude - UJJAIN.longitude) * 4.0 / 1440.0

            self.assertTrue(
                isclose(correction, expected_correction, abs_tol=0.0001),
                f"Correction {correction:.6f} should match expected {expected_correction:.6f}",
            )

    def test_ahargana_adjustment_increases_eastward(self):
        """Test that ahargana increases for locations east of Ujjain."""
        # Mumbai is west of Ujjain, Delhi is east
        mumbai = get_location_by_name("Mumbai")
        kolkata = get_location_by_name("Kolkata")

        ahargana_mumbai = adjust_ahargana_for_location(self.ahargana_test, mumbai)
        ahargana_kolkata = adjust_ahargana_for_location(self.ahargana_test, kolkata)

        # Kolkata (east) should have larger ahargana (sun rises earlier)
        self.assertGreater(
            ahargana_kolkata,
            ahargana_mumbai,
            "Eastern location should have larger adjusted ahargana",
        )

    def test_location_offset_info_structure(self):
        """Test that location offset info returns expected structure."""
        delhi = get_location_by_name("Delhi")
        info = get_location_offset_info(delhi)

        expected_keys = [
            "location_name",
            "longitude_diff",
            "time_diff_minutes",
            "time_diff_hours",
            "sunrise_offset",
        ]

        for key in expected_keys:
            self.assertIn(key, info, f"Offset info should contain key '{key}'")

    def test_offset_info_calculations(self):
        """Test that offset info calculations are correct."""
        # Test with location 10° east of Ujjain
        test_loc = Location(latitude=23.0, longitude=85.76, timezone=5.5)  # 10° east

        info = get_location_offset_info(test_loc)

        # 10° longitude difference
        self.assertTrue(isclose(info["longitude_diff"], 10.0, abs_tol=0.01))

        # 10° = 40 minutes (4 min/degree)
        self.assertTrue(isclose(info["time_diff_minutes"], 40.0, abs_tol=0.1))

        # 40 minutes = 0.667 hours
        self.assertTrue(isclose(info["time_diff_hours"], 40.0 / 60.0, abs_tol=0.01))


class TestExtremeLocations(unittest.TestCase):
    """Test calculations at extreme geographic locations."""

    def setUp(self):
        """Set up test data."""
        self.ahargana_test = days_since_kali(gregorian_to_jdn(2024, 4, 15))

        # Extreme test locations
        self.north_pole = Location(latitude=90.0, longitude=0.0, timezone=0.0)
        self.south_pole = Location(latitude=-90.0, longitude=0.0, timezone=0.0)
        self.equator = Location(latitude=0.0, longitude=75.76, timezone=5.5)
        self.high_north = Location(latitude=70.0, longitude=75.76, timezone=5.5)
        self.southern_hemisphere = Location(
            latitude=-25.0, longitude=75.76, timezone=5.5
        )

    def test_equator_location(self):
        """Test calculations at the equator."""
        correction = calculate_longitude_correction(self.equator)

        # Should have minimal correction (same longitude as Ujjain)
        self.assertTrue(abs(correction) < 0.01)

        # Ahargana adjustment should work
        adjusted = adjust_ahargana_for_location(self.ahargana_test, self.equator)
        self.assertIsInstance(adjusted, float)

    def test_high_northern_latitude(self):
        """Test calculations at high northern latitudes."""
        # 70°N - Arctic region
        correction = calculate_longitude_correction(self.high_north)

        # Longitude correction should still work
        self.assertIsInstance(correction, float)

        adjusted = adjust_ahargana_for_location(self.ahargana_test, self.high_north)
        self.assertIsInstance(adjusted, float)

    def test_southern_hemisphere(self):
        """Test calculations in southern hemisphere."""
        correction = calculate_longitude_correction(self.southern_hemisphere)
        self.assertIsInstance(correction, float)

        adjusted = adjust_ahargana_for_location(
            self.ahargana_test, self.southern_hemisphere
        )
        self.assertIsInstance(adjusted, float)

    def test_extreme_western_longitude(self):
        """Test calculations at extreme western longitudes."""
        west_location = Location(latitude=23.0, longitude=-150.0, timezone=-10.0)

        correction = calculate_longitude_correction(west_location)

        # Should have large negative correction (far west)
        self.assertLess(correction, -0.5)

        adjusted = adjust_ahargana_for_location(self.ahargana_test, west_location)
        self.assertLess(adjusted, self.ahargana_test)

    def test_extreme_eastern_longitude(self):
        """Test calculations at extreme eastern longitudes."""
        east_location = Location(latitude=23.0, longitude=150.0, timezone=10.0)

        correction = calculate_longitude_correction(east_location)

        # Should have large positive correction (far east)
        self.assertGreater(correction, 0.1)

        adjusted = adjust_ahargana_for_location(self.ahargana_test, east_location)
        self.assertGreater(adjusted, self.ahargana_test)

    def test_date_line_crossing(self):
        """Test locations near international date line."""
        just_west = Location(latitude=0.0, longitude=179.0, timezone=12.0)
        just_east = Location(latitude=0.0, longitude=-179.0, timezone=-12.0)

        correction_west = calculate_longitude_correction(just_west)
        correction_east = calculate_longitude_correction(just_east)

        # Both should be far from Ujjain
        self.assertIsInstance(correction_west, float)
        self.assertIsInstance(correction_east, float)


class TestLagnaAtExtremeLatitudes(unittest.TestCase):
    """Test lagna (ascendant) calculations at extreme latitudes."""

    def setUp(self):
        """Set up test data."""
        self.ahargana_test = days_since_kali(
            gregorian_to_jdn(2024, 6, 21)
        )  # Summer solstice

        # Extreme latitude locations
        self.arctic = Location(latitude=70.0, longitude=75.76, timezone=5.5)
        self.antarctic = Location(latitude=-70.0, longitude=75.76, timezone=5.5)
        self.equator = Location(latitude=0.0, longitude=75.76, timezone=5.5)

    def test_lagna_at_normal_latitude(self):
        """Test lagna calculation at normal Indian latitude."""
        delhi = get_location_by_name("Delhi")

        lagna_info = get_lagna(self.ahargana_test, delhi.latitude, delhi.longitude)

        # Should have valid structure
        self.assertIn("rashi_index", lagna_info)
        self.assertIn("rashi_name", lagna_info)
        self.assertIn("degree_in_rashi", lagna_info)

        # Rashi index should be in [0, 11]
        self.assertTrue(0 <= lagna_info["rashi_index"] < 12)

    def test_lagna_at_equator(self):
        """Test lagna calculation at equator."""
        lagna_info = get_lagna(
            self.ahargana_test, self.equator.latitude, self.equator.longitude
        )

        # Should return valid lagna
        self.assertIn("rashi_index", lagna_info)
        self.assertTrue(0 <= lagna_info["rashi_index"] < 12)

    def test_lagna_various_times_of_day(self):
        """Test lagna at different times of day."""
        delhi = get_location_by_name("Delhi")

        # Test at 6-hour intervals
        for hour_offset in [0, 6, 12, 18]:
            ahargana = self.ahargana_test + hour_offset / 24.0

            lagna_info = get_lagna(ahargana, delhi.latitude, delhi.longitude)

            # Should have valid rashi
            self.assertTrue(0 <= lagna_info["rashi_index"] < 12)

    def test_lagna_progression_through_day(self):
        """Test that lagna progresses through signs during the day."""
        delhi = get_location_by_name("Delhi")

        rashis = []
        for hour in range(0, 24, 3):  # Every 3 hours
            ahargana = self.ahargana_test + hour / 24.0
            lagna_info = get_lagna(ahargana, delhi.latitude, delhi.longitude)
            rashis.append(lagna_info["rashi_index"])

        # Should see multiple different rashis over 24 hours
        unique_rashis = set(rashis)
        self.assertGreater(
            len(unique_rashis), 3, "Lagna should change multiple times over 24 hours"
        )


class TestCustomLocations(unittest.TestCase):
    """Test creation and usage of custom locations."""

    def setUp(self):
        """Set up test data."""
        self.ahargana_test = days_since_kali(gregorian_to_jdn(2024, 4, 15))

    def test_create_custom_location(self):
        """Test creating a custom location."""
        custom = Location(
            latitude=40.7128, longitude=-74.0060, timezone=-5.0
        )  # New York

        self.assertEqual(custom.latitude, 40.7128)
        self.assertEqual(custom.longitude, -74.0060)
        self.assertEqual(custom.timezone, -5.0)

    def test_custom_location_correction(self):
        """Test longitude correction for custom location."""
        tokyo = Location(latitude=35.6762, longitude=139.6503, timezone=9.0)

        correction = calculate_longitude_correction(tokyo)

        # Tokyo is east of Ujjain, should have positive correction
        self.assertGreater(correction, 0)

    def test_custom_location_ahargana_adjustment(self):
        """Test ahargana adjustment for custom location."""
        london = Location(latitude=51.5074, longitude=-0.1278, timezone=0.0)

        adjusted = adjust_ahargana_for_location(self.ahargana_test, london)

        # London is west of Ujjain, adjusted ahargana should be less
        self.assertLess(adjusted, self.ahargana_test)

    def test_zero_coordinate_location(self):
        """Test location at (0, 0) - Gulf of Guinea."""
        null_island = Location(latitude=0.0, longitude=0.0, timezone=0.0)

        correction = calculate_longitude_correction(null_island)
        self.assertIsInstance(correction, float)

        adjusted = adjust_ahargana_for_location(self.ahargana_test, null_island)
        self.assertIsInstance(adjusted, float)


class TestLocationEdgeCases(unittest.TestCase):
    """Test edge cases in location handling."""

    def test_location_with_fractional_coordinates(self):
        """Test location with high-precision fractional coordinates."""
        precise = Location(latitude=23.123456789, longitude=75.987654321, timezone=5.5)

        correction = calculate_longitude_correction(precise)
        self.assertIsInstance(correction, float)

    def test_location_at_boundary_latitudes(self):
        """Test locations at exact boundary latitudes."""
        lat_90_north = Location(latitude=90.0, longitude=75.76, timezone=5.5)
        lat_90_south = Location(latitude=-90.0, longitude=75.76, timezone=5.5)

        # Should not crash
        correction_n = calculate_longitude_correction(lat_90_north)
        correction_s = calculate_longitude_correction(lat_90_south)

        self.assertIsInstance(correction_n, float)
        self.assertIsInstance(correction_s, float)

    def test_location_at_boundary_longitudes(self):
        """Test locations at exact boundary longitudes."""
        lon_180_east = Location(latitude=23.0, longitude=180.0, timezone=12.0)
        lon_180_west = Location(latitude=23.0, longitude=-180.0, timezone=-12.0)

        correction_e = calculate_longitude_correction(lon_180_east)
        correction_w = calculate_longitude_correction(lon_180_west)

        self.assertIsInstance(correction_e, float)
        self.assertIsInstance(correction_w, float)

    def test_location_with_unusual_timezone(self):
        """Test location with fractional timezone offset."""
        # India uses UTC+5:30, Nepal uses UTC+5:45
        kathmandu = get_location_by_name("Kathmandu")

        # Nepal timezone should be 5.75 hours
        self.assertTrue(
            isclose(kathmandu.timezone, 5.75, abs_tol=0.01),
            f"Kathmandu timezone should be ~5.75, got {kathmandu.timezone}",
        )

    def test_same_longitude_different_latitude(self):
        """Test that latitude doesn't affect longitude correction."""
        loc_north = Location(latitude=50.0, longitude=75.76, timezone=5.5)
        loc_south = Location(latitude=10.0, longitude=75.76, timezone=5.5)

        correction_north = calculate_longitude_correction(loc_north)
        correction_south = calculate_longitude_correction(loc_south)

        # Both should have same longitude correction (minimal, same as Ujjain)
        self.assertTrue(
            isclose(correction_north, correction_south, abs_tol=0.0001),
            "Longitude correction should be independent of latitude",
        )


class TestLocationConsistency(unittest.TestCase):
    """Test consistency across location-related functions."""

    def setUp(self):
        """Set up test data."""
        self.ahargana_test = days_since_kali(gregorian_to_jdn(2024, 4, 15))

    def test_all_indian_cities_have_ist_timezone(self):
        """Test that all Indian cities use IST (UTC+5:30)."""
        indian_cities = [
            "Delhi",
            "Mumbai",
            "Kolkata",
            "Chennai",
            "Bangalore",
            "Hyderabad",
            "Ahmedabad",
            "Pune",
            "Jaipur",
            "Surat",
        ]

        for city_name in indian_cities:
            city = get_location_by_name(city_name)
            self.assertTrue(
                isclose(city.timezone, 5.5, abs_tol=0.01),
                f"{city_name} should have IST timezone (5.5), got {city.timezone}",
            )

    def test_longitude_correction_reversibility(self):
        """Test that longitude correction is consistent."""
        delhi = get_location_by_name("Delhi")

        correction = calculate_longitude_correction(delhi)
        adjusted = adjust_ahargana_for_location(self.ahargana_test, delhi)

        # Manual calculation should match
        expected_adjusted = self.ahargana_test + correction

        self.assertTrue(
            isclose(adjusted, expected_adjusted, abs_tol=0.0001),
            "Adjusted ahargana should match manual calculation",
        )

    def test_predefined_location_immutability(self):
        """Test that predefined locations return consistent data."""
        delhi1 = get_location_by_name("Delhi")
        delhi2 = get_location_by_name("Delhi")

        self.assertEqual(delhi1.latitude, delhi2.latitude)
        self.assertEqual(delhi1.longitude, delhi2.longitude)
        self.assertEqual(delhi1.timezone, delhi2.timezone)


if __name__ == "__main__":
    unittest.main()
