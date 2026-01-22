import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
#!/usr/bin/env python3
"""
Tests for Regional Calendar Systems
====================================

Validates Amanta vs Purnimanta lunar month systems and related functions.
"""

import unittest
import sys

# Add src to path for imports
sys.path.insert(0, "src")

from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali
from surya_siddhanta.calendar.calendar import (
    get_lunar_month_name,
    get_lunar_month_number,
    is_shukla_paksha,
    is_krishna_paksha,
    get_paksha,
)


class TestRegionalCalendars(unittest.TestCase):
    """
    Test suite for Amanta and Purnimanta calendar variants.
    Reference: "The Calendars of India" by Vinod K. Mishra, Section 4.5
    """

    def setUp(self):
        """Set up test data for known astronomical events."""
        # Date: April 8, 2024 (New Moon - Amavasya)
        # This is the beginning of Chaitra in the Amanta system
        self.ahargana_new_moon = days_since_kali(gregorian_to_jdn(2024, 4, 8))

        # Date: April 23, 2024 (Full Moon - Purnima)
        # Chaitra Purnima - this defines the Chaitra month
        self.ahargana_full_moon = days_since_kali(gregorian_to_jdn(2024, 4, 23))

        # Date: May 8, 2024 (Next New Moon)
        self.ahargana_next_new_moon = days_since_kali(gregorian_to_jdn(2024, 5, 8))

        # A day in Krishna Paksha (waning phase)
        self.ahargana_krishna_paksha = days_since_kali(gregorian_to_jdn(2024, 5, 1))

        # A day in Shukla Paksha (waxing phase)
        self.ahargana_shukla_paksha = days_since_kali(gregorian_to_jdn(2024, 4, 15))

    def test_lunar_month_amanta_system(self):
        """Test Amanta (month ends at new moon) system."""
        # [Sec 4.5] Amanta month starts the day after new moon

        # On new moon day, the old month is ending
        self.assertEqual(
            get_lunar_month_name(self.ahargana_new_moon, "amanta"), "Phalguna"
        )

        # Day after new moon, new month starts
        self.assertEqual(
            get_lunar_month_name(self.ahargana_new_moon + 1, "amanta"), "Chaitra"
        )

        # During the month of Chaitra
        self.assertEqual(
            get_lunar_month_name(self.ahargana_shukla_paksha, "amanta"), "Chaitra"
        )
        self.assertEqual(
            get_lunar_month_name(self.ahargana_full_moon, "amanta"), "Chaitra"
        )
        self.assertEqual(
            get_lunar_month_name(self.ahargana_krishna_paksha, "amanta"), "Chaitra"
        )

        # Just before next new moon, still Chaitra
        self.assertEqual(
            get_lunar_month_name(self.ahargana_next_new_moon - 1, "amanta"), "Chaitra"
        )

        # At next new moon, Chaitra ends
        self.assertEqual(
            get_lunar_month_name(self.ahargana_next_new_moon, "amanta"), "Chaitra"
        )

    def test_lunar_month_purnimanta_system(self):
        """Test Purnimanta (month ends at full moon) system."""
        # [Sec 4.5] Purnimanta month changes the day after full moon

        # In this system, Krishna Paksha of Chaitra comes *before* Shukla Paksha
        # The month of Chaitra starts after Phalguna Purnima

        # Test a date just after new moon (Shukla Paksha)
        # This is the start of the bright half of Chaitra
        self.assertEqual(
            get_lunar_month_name(self.ahargana_new_moon + 1, "purnimanta"), "Chaitra"
        )

        # On full moon day, the month is still Chaitra
        self.assertEqual(
            get_lunar_month_name(self.ahargana_full_moon, "purnimanta"), "Chaitra"
        )

        # Day after full moon, new month (Vaishakha) starts its Krishna Paksha
        self.assertEqual(
            get_lunar_month_name(self.ahargana_full_moon + 1, "purnimanta"), "Vaishakha"
        )

        # During the dark half (Krishna Paksha) after Chaitra Purnima
        self.assertEqual(
            get_lunar_month_name(self.ahargana_krishna_paksha, "purnimanta"),
            "Vaishakha",
        )

    def test_lunar_month_number(self):
        """Test numerical representation of lunar months."""
        # [Sec 4.5]
        # Chaitra should be month 1
        self.assertEqual(
            get_lunar_month_number(self.ahargana_new_moon + 1, "amanta"), 1
        )

        # Vaishakha should be month 2
        self.assertEqual(
            get_lunar_month_number(self.ahargana_full_moon + 1, "purnimanta"), 2
        )

        # Test a few other months
        # June 2024 = Jyeshtha/Ashadha
        ahargana_june = days_since_kali(gregorian_to_jdn(2024, 6, 15))
        self.assertEqual(get_lunar_month_name(ahargana_june, "amanta"), "Jyeshtha")
        self.assertEqual(get_lunar_month_number(ahargana_june, "amanta"), 3)

        self.assertEqual(get_lunar_month_name(ahargana_june, "purnimanta"), "Jyeshtha")
        self.assertEqual(get_lunar_month_number(ahargana_june, "purnimanta"), 3)

    def test_paksha_detection(self):
        """Test Shukla and Krishna Paksha detection."""
        # [Sec 4.5] Shukla Paksha = waxing, Krishna Paksha = waning

        # Shukla Paksha tests (waxing, after new moon)
        self.assertTrue(is_shukla_paksha(self.ahargana_shukla_paksha))
        self.assertFalse(is_krishna_paksha(self.ahargana_shukla_paksha))
        self.assertEqual(get_paksha(self.ahargana_shukla_paksha), "Shukla Paksha")

        # Krishna Paksha tests (waning, after full moon)
        self.assertTrue(is_krishna_paksha(self.ahargana_krishna_paksha))
        self.assertFalse(is_shukla_paksha(self.ahargana_krishna_paksha))
        self.assertEqual(get_paksha(self.ahargana_krishna_paksha), "Krishna Paksha")

        # Boundary condition: exactly at full moon (Tithi 15)
        self.assertTrue(is_shukla_paksha(self.ahargana_full_moon))

        # Boundary condition: just after full moon
        self.assertTrue(is_krishna_paksha(self.ahargana_full_moon + 0.5))

    def test_unknown_system(self):
        """Test that an unknown system raises an error."""
        with self.assertRaises(ValueError):
            get_lunar_month_name(self.ahargana_new_moon, "unknown_system")
        with self.assertRaises(ValueError):
            get_lunar_month_number(self.ahargana_new_moon, "unknown_system")


if __name__ == "__main__":
    unittest.main()
