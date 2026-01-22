import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
#!/usr/bin/env python3
"""
Tests for Geographic Location Support
======================================

Validates location data and time adjustment calculations.
"""

import unittest
import sys
from math import isclose

# Add src to path for imports
sys.path.insert(0, "src")

from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali
from surya_siddhanta.geography.location import (
    Location,
    UJJAIN,
    get_location_by_name,
    list_available_locations,
    calculate_longitude_correction,
    adjust_ahargana_for_location,
    get_location_offset_info,
)


class TestGeography(unittest.TestCase):
    """
    Test suite for geographic location functions.
    Reference: "The Calendars of India" by Vinod K. Mishra, Section 5.4
    """

    def setUp(self):
        """Set up test data."""
        self.ahargana = days_since_kali(gregorian_to_jdn(2024, 4, 15))

    def test_location_dataclass(self):
        """Test the Location dataclass."""
        loc = Location(name="Test", latitude=10.0, longitude=20.0, timezone_offset=5.5)
        self.assertEqual(loc.name, "Test")
        self.assertEqual(str(loc), "Test (10.00°N, 20.00°E, UTC+5.5)")

    def test_predefined_locations(self):
        """Test predefined location data."""
        # [Sec 5.4] Ujjain is the prime meridian
        self.assertEqual(UJJAIN.name, "Ujjain (Avanti)")
        self.assertAlmostEqual(UJJAIN.latitude, 23.18)
        self.assertAlmostEqual(UJJAIN.longitude, 75.76)

        delhi = get_location_by_name("delhi")
        self.assertEqual(delhi.name, "Delhi")

        mumbai = get_location_by_name("Mumbai")  # Test case-insensitivity
        self.assertEqual(mumbai.name, "Mumbai")

    def test_list_available_locations(self):
        """Test listing of available locations."""
        locations = list_available_locations()
        self.assertIn("ujjain", locations)
        self.assertIn("delhi", locations)
        self.assertGreater(len(locations), 15)

    def test_get_location_by_name_error(self):
        """Test that getting an unknown location raises an error."""
        with self.assertRaises(ValueError):
            get_location_by_name("unknown_city")

    def test_calculate_longitude_correction(self):
        """Test longitude time correction calculation."""
        # [Sec 5.4] 1 degree longitude = 4 minutes of time

        # For Ujjain, correction should be zero
        self.assertEqual(calculate_longitude_correction(UJJAIN), 0)

        # For a location 15 degrees east of Ujjain
        loc_east = Location("East", 20, UJJAIN.longitude + 15)
        correction = calculate_longitude_correction(loc_east)
        expected_minutes = 15 * 4
        expected_days = expected_minutes / (24 * 60)
        self.assertAlmostEqual(correction, expected_days)

        # For a location 10 degrees west of Ujjain
        loc_west = Location("West", 20, UJJAIN.longitude - 10)
        correction = calculate_longitude_correction(loc_west)
        expected_minutes = -10 * 4
        expected_days = expected_minutes / (24 * 60)
        self.assertAlmostEqual(correction, expected_days)

    def test_adjust_ahargana_for_location(self):
        """Test Ahargana adjustment for location."""
        # For Ujjain, ahargana should be unchanged
        self.assertEqual(
            adjust_ahargana_for_location(self.ahargana, UJJAIN), self.ahargana
        )

        # For a location east of Ujjain, ahargana should increase
        delhi = get_location_by_name("delhi")
        self.assertGreater(delhi.longitude, UJJAIN.longitude)
        ahargana_delhi = adjust_ahargana_for_location(self.ahargana, delhi)
        self.assertGreater(ahargana_delhi, self.ahargana)

        # For a location west of Ujjain, ahargana should decrease
        mumbai = get_location_by_name("mumbai")
        self.assertLess(mumbai.longitude, UJJAIN.longitude)
        ahargana_mumbai = adjust_ahargana_for_location(self.ahargana, mumbai)
        self.assertLess(ahargana_mumbai, self.ahargana)

    def test_get_location_offset_info(self):
        """Test retrieval of location offset information."""
        # [Sec 5.4]
        mumbai = get_location_by_name("mumbai")
        info = get_location_offset_info(mumbai)

        self.assertEqual(info["direction"], "west")
        self.assertEqual(info["timing"], "later")
        self.assertLess(info["offset_minutes"], 0)
        self.assertTrue(
            isclose(info["longitude_diff_degrees"], mumbai.longitude - UJJAIN.longitude)
        )
        self.assertIn("sunrise occurs", info["description"])


if __name__ == "__main__":
    unittest.main()
