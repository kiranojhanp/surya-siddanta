import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
#!/usr/bin/env python3
"""
Tests for Era Systems
=====================

Validates conversions between Kali Yuga, Vikram Samvat, and Shalivahana Shaka eras.
"""

import unittest
import sys

# Add src to path for imports
sys.path.insert(0, "src")

from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali
from surya_siddhanta.time.eras import (
    kali_year_from_ahargana,
    kali_to_vikram_samvat,
    kali_to_shalivahana_shaka,
    vikram_samvat_to_kali,
    shalivahana_shaka_to_kali,
    gregorian_year_to_kali_approximate,
    gregorian_year_to_vikram_samvat_approximate,
    gregorian_year_to_shalivahana_shaka_approximate,
    get_era_year,
    format_date_in_era,
    get_all_era_years,
    get_era_info,
)


class TestEraSystems(unittest.TestCase):
    """
    Test suite for era conversions.
    Reference: "The Calendars of India" by Vinod K. Mishra, Chapter 6
    """

    def setUp(self):
        """Set up test data."""
        # Test date: April 15, 2024
        self.jdn_2024 = gregorian_to_jdn(2024, 4, 15)
        self.ahargana_2024 = days_since_kali(self.jdn_2024)  # ~1867100.5

        # Test date: January 1, 2000 (J2000.0)
        self.jdn_2000 = gregorian_to_jdn(2000, 1, 1)
        self.ahargana_2000 = days_since_kali(self.jdn_2000)

        # Kali Yuga epoch date: Feb 18, 3102 BCE
        self.jdn_kali_epoch = gregorian_to_jdn(-3101, 2, 18)
        self.ahargana_kali_epoch = days_since_kali(self.jdn_kali_epoch)

    def test_kali_year_from_ahargana(self):
        """Test Kali Yuga year calculation from Ahargana."""
        # [Ch. 6]
        # At Kali Yuga epoch, year 1 starts
        self.assertEqual(kali_year_from_ahargana(0), 1)
        self.assertEqual(kali_year_from_ahargana(self.ahargana_kali_epoch), 1)

        # For 2024, Kali year is 5125
        # The year increments around March/April
        # Ahargana for April 15, 2024 should be in Kali Year 5126
        # Ahargana for Jan 1, 2024 should be in Kali Year 5125
        jdn_jan_2024 = gregorian_to_jdn(2024, 1, 1)
        ahargana_jan_2024 = days_since_kali(jdn_jan_2024)

        self.assertEqual(kali_year_from_ahargana(ahargana_jan_2024), 5125)
        self.assertEqual(kali_year_from_ahargana(self.ahargana_2024), 5126)

        # Test a date before the Kali Yuga epoch
        jdn_before = gregorian_to_jdn(-3102, 1, 1)
        ahargana_before = days_since_kali(jdn_before)
        self.assertEqual(kali_year_from_ahargana(ahargana_before), 0)

    def test_kali_to_vikram_samvat(self):
        """Test Kali Yuga to Vikram Samvat conversion."""
        # [Ch. 6] Vikram Samvat = Kali Year - 3045
        self.assertEqual(kali_to_vikram_samvat(3045), 0)
        self.assertEqual(kali_to_vikram_samvat(3046), 1)

        # For 2024, Kali year 5126
        self.assertEqual(kali_to_vikram_samvat(5126), 2081)

        # Check reverse
        self.assertEqual(vikram_samvat_to_kali(2081), 5126)

    def test_kali_to_shalivahana_shaka(self):
        """Test Kali Yuga to Shalivahana Shaka conversion."""
        # [Ch. 6] Shalivahana Shaka = Kali Year - 3179
        self.assertEqual(kali_to_shalivahana_shaka(3179), 0)
        self.assertEqual(kali_to_shalivahana_shaka(3180), 1)

        # For 2024, Kali year 5126
        self.assertEqual(kali_to_shalivahana_shaka(5126), 1947)

        # Check reverse
        self.assertEqual(shalivahana_shaka_to_kali(1947), 5126)

    def test_gregorian_approximations(self):
        """Test approximate Gregorian to era conversions."""
        # [Ch. 6] These are approximations, only valid for part of the year
        self.assertEqual(gregorian_year_to_kali_approximate(2024), 5126)
        self.assertEqual(gregorian_year_to_vikram_samvat_approximate(2024), 2081)
        self.assertEqual(gregorian_year_to_shalivahana_shaka_approximate(2024), 1946)

        # Test BCE dates
        self.assertEqual(gregorian_year_to_kali_approximate(-3101), 1)
        self.assertEqual(gregorian_year_to_vikram_samvat_approximate(-56), 1)

    def test_get_era_year(self):
        """Test unified get_era_year function."""
        # [Ch. 6]
        # Test with ahargana for April 2024
        self.assertEqual(get_era_year(self.ahargana_2024, "kali"), 5126)
        self.assertEqual(get_era_year(self.ahargana_2024, "vikram_samvat"), 2081)
        self.assertEqual(get_era_year(self.ahargana_2024, "shalivahana_shaka"), 1947)

        # Test case-insensitivity and aliases
        self.assertEqual(get_era_year(self.ahargana_2024, "KALI_YUGA"), 5126)
        self.assertEqual(get_era_year(self.ahargana_2024, "Vikram"), 2081)
        self.assertEqual(get_era_year(self.ahargana_2024, "Shaka"), 1947)

        # Test error handling
        with self.assertRaises(ValueError):
            get_era_year(self.ahargana_2024, "unknown_era")

    def test_format_date_in_era(self):
        """Test era date formatting."""
        self.assertEqual(
            format_date_in_era(self.ahargana_2024, "kali"), "Kali Yuga 5126"
        )
        self.assertEqual(
            format_date_in_era(self.ahargana_2024, "vikram_samvat"),
            "Vikram Samvat 2081",
        )
        self.assertEqual(
            format_date_in_era(self.ahargana_2024, "shaka"), "Shalivahana Shaka 1947"
        )

        with self.assertRaises(ValueError):
            format_date_in_era(self.ahargana_2024, "unknown_era")

    def test_get_all_era_years(self):
        """Test getting all era years at once."""
        expected = {"kali_yuga": 5126, "vikram_samvat": 2081, "shalivahana_shaka": 1947}
        self.assertEqual(get_all_era_years(self.ahargana_2024), expected)

    def test_get_era_info(self):
        """Test era metadata retrieval."""
        # [Ch. 6]
        kali_info = get_era_info("kali")
        self.assertEqual(kali_info["name"], "Kali Yuga")
        self.assertEqual(kali_info["epoch_date"], "February 18, 3102 BCE")

        vikram_info = get_era_info("vikram")
        self.assertEqual(vikram_info["name"], "Vikram Samvat")
        self.assertEqual(vikram_info["epoch_date"], "57 BCE")

        shaka_info = get_era_info("shalivahana_shaka")
        self.assertEqual(shaka_info["name"], "Shalivahana Shaka")
        self.assertEqual(shaka_info["epoch_date"], "March 22, 78 CE")

        with self.assertRaises(ValueError):
            get_era_info("unknown_era")


if __name__ == "__main__":
    unittest.main()
