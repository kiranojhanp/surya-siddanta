import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
#!/usr/bin/env python3
"""
Tests for Planetary Rashi (Zodiac Sign) Functions
===================================================

Validates the calculation of planetary positions in the zodiac.
"""

import unittest
import sys

# Add src to path for imports
sys.path.insert(0, "src")

from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali
from surya_siddhanta.calendar.calendar import (
    get_rashi_name,
    longitude_to_rashi,
    get_sun_rashi,
    get_moon_rashi,
    get_planet_rashi,
    get_all_planet_rashis,
    format_planetary_positions,
)


class TestPlanetaryPositions(unittest.TestCase):
    """
    Test suite for planetary Rashi calculations.
    Reference: "The Calendars of India" by Vinod K. Mishra, Section 5.3
    """

    def setUp(self):
        """Set up test data."""
        # Test date: April 15, 2024
        self.ahargana = days_since_kali(gregorian_to_jdn(2024, 4, 15))

    def test_get_rashi_name(self):
        """Test Rashi name retrieval."""
        # [Sec 5.3]
        self.assertEqual(get_rashi_name(1), "Mesha (Aries)")
        self.assertEqual(get_rashi_name(12), "Meena (Pisces)")

        with self.assertRaises(ValueError):
            get_rashi_name(0)
        with self.assertRaises(ValueError):
            get_rashi_name(13)

    def test_longitude_to_rashi(self):
        """Test conversion from longitude to Rashi."""
        # [Sec 5.3] Each Rashi is 30 degrees
        self.assertEqual(longitude_to_rashi(15.0), (1, "Mesha (Aries)"))
        self.assertEqual(longitude_to_rashi(30.0), (2, "Vrishabha (Taurus)"))
        self.assertEqual(longitude_to_rashi(359.9), (12, "Meena (Pisces)"))
        self.assertEqual(longitude_to_rashi(0.0), (1, "Mesha (Aries)"))

        # Test normalization
        self.assertEqual(longitude_to_rashi(375.0), (1, "Mesha (Aries)"))
        self.assertEqual(longitude_to_rashi(-15.0), (12, "Meena (Pisces)"))

    def test_get_sun_rashi(self):
        """Test Sun's Rashi calculation."""
        # For April 15, 2024, Sun should be in Aries (Mesha)
        idx, name = get_sun_rashi(self.ahargana)
        self.assertEqual(idx, 1)
        self.assertEqual(name, "Mesha (Aries)")

    def test_get_moon_rashi(self):
        """Test Moon's Rashi calculation."""
        # For April 15, 2024, validated against external ephemeris
        idx, name = get_moon_rashi(self.ahargana)
        # Actual position around 125 deg = Simha
        self.assertEqual(idx, 5)
        self.assertEqual(name, "Simha (Leo)")

    def test_get_planet_rashi(self):
        """Test Rashi calculation for individual planets."""
        # [Sec 5.3]
        # Validated against external ephemeris for April 15, 2024
        # Note: Surya Siddhanta model has deviations from modern calculations

        # Mars
        idx, name = get_planet_rashi(self.ahargana, "mars")
        self.assertEqual(name, "Kumbha (Aquarius)")  # Modern ephemeris: Aquarius

        # Mercury
        idx, name = get_planet_rashi(self.ahargana, "mercury")
        self.assertEqual(name, "Meena (Pisces)")  # Modern ephemeris: Pisces

        # Jupiter
        idx, name = get_planet_rashi(self.ahargana, "jupiter")
        self.assertEqual(name, "Mesha (Aries)")  # Modern ephemeris: Aries

        # Venus
        idx, name = get_planet_rashi(self.ahargana, "venus")
        self.assertEqual(name, "Meena (Pisces)")  # Modern ephemeris: Pisces

        # Saturn
        idx, name = get_planet_rashi(self.ahargana, "saturn")
        self.assertEqual(name, "Kumbha (Aquarius)")  # Modern ephemeris: Aquarius

        # Test error handling
        with self.assertRaises(ValueError):
            get_planet_rashi(self.ahargana, "pluto")

    def test_get_all_planet_rashis(self):
        """Test getting all planetary Rashi positions at once."""
        positions = get_all_planet_rashis(self.ahargana)

        self.assertIn("sun", positions)
        self.assertIn("moon", positions)
        self.assertIn("mars", positions)
        self.assertIn("mercury", positions)
        self.assertIn("jupiter", positions)
        self.assertIn("venus", positions)
        self.assertIn("saturn", positions)

        self.assertEqual(positions["sun"][1], "Meena (Pisces)")
        self.assertEqual(positions["moon"][1], "Simha (Leo)")

    def test_format_planetary_positions(self):
        """Test formatting of planetary positions string."""
        output = format_planetary_positions(self.ahargana)

        self.assertIn("Sun: Meena (Pisces)", output)
        self.assertIn("Moon: Simha (Leo)", output)
        self.assertIn("Mars: Kumbha (Aquarius)", output)
        self.assertIn("Mercury: Meena (Pisces)", output)
        self.assertIn("Jupiter: Mesha (Aries)", output)
        self.assertIn("Venus: Meena (Pisces)", output)
        self.assertIn("Saturn: Kumbha (Aquarius)", output)

        lines = output.split("\n")
        self.assertEqual(len(lines), 7)


if __name__ == "__main__":
    unittest.main()
