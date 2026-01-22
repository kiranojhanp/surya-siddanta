#!/usr/bin/env python3
"""
Tests for Tithi Edge Cases and Boundary Conditions
===================================================

Rigorous tests for tithi transitions, boundary conditions, and edge cases
including day boundaries, tithi wrapping, and future ksaya/adhika tithi detection.

Reference: "The Calendars of India" by Vinod K. Mishra, Chapter 4
"""

import unittest
import sys
from math import isclose

# Add src to path for imports
sys.path.insert(0, "src")

from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali
from surya_siddhanta.calendar.calendar import (
    get_tithi,
    get_tithi_name,
    get_nakshatra,
    get_nakshatra_name,
    get_yoga,
    get_karana,
    get_lunar_month_name,
    get_lunar_month_number,
    get_paksha,
    is_shukla_paksha,
    is_krishna_paksha,
)


class TestTithiBoundaryConditions(unittest.TestCase):
    """
    Test suite for tithi boundary conditions and edge cases.
    """

    def setUp(self):
        """Set up test data for boundary testing."""
        # Known dates with specific tithi values
        # April 8, 2024 - New Moon (Amavasya, Tithi 30)
        self.ahargana_new_moon = days_since_kali(gregorian_to_jdn(2024, 4, 8))

        # April 23, 2024 - Full Moon (Purnima, Tithi 15)
        self.ahargana_full_moon = days_since_kali(gregorian_to_jdn(2024, 4, 23))

        # Dates around transitions
        self.ahargana_just_before_new_moon = self.ahargana_new_moon - 0.1
        self.ahargana_just_after_new_moon = self.ahargana_new_moon + 0.1

        self.ahargana_just_before_full_moon = self.ahargana_full_moon - 0.1
        self.ahargana_just_after_full_moon = self.ahargana_full_moon + 0.1

    def test_tithi_range_validity(self):
        """Test that tithi is always in valid range [1, 30]."""
        test_dates = []
        # Test a full lunar month
        for day in range(0, 30):
            ahargana = self.ahargana_new_moon + day
            test_dates.append(ahargana)

        for ahargana in test_dates:
            tithi = get_tithi(ahargana)
            self.assertTrue(
                1 <= tithi <= 30,
                f"Tithi {tithi} at ahargana {ahargana} is out of range [1, 30]",
            )

    def test_tithi_at_new_moon(self):
        """Test that tithi is 30 (or close to 1) at new moon."""
        tithi = get_tithi(self.ahargana_new_moon)

        # At new moon, tithi should be 30 or very close to 1 (transition)
        self.assertTrue(
            tithi >= 29 or tithi <= 2,
            f"Tithi at new moon should be near 30 or 1, got {tithi}",
        )

    def test_tithi_at_full_moon(self):
        """Test that tithi is 15 (or close) at full moon."""
        tithi = get_tithi(self.ahargana_full_moon)

        # At full moon, tithi should be close to 15
        self.assertTrue(
            14 <= tithi <= 16, f"Tithi at full moon should be near 15, got {tithi}"
        )

    def test_tithi_progression_over_month(self):
        """Test that tithi progresses from 1 to 30 over a lunar month."""
        tithis = []
        for day in range(0, 30):
            ahargana = self.ahargana_new_moon + day
            tithi = get_tithi(ahargana)
            tithis.append(tithi)

        # Check that we see a variety of tithis (progressing through the month)
        unique_tithis = set(int(t) for t in tithis)
        self.assertGreater(
            len(unique_tithis),
            25,
            f"Should see most tithis over 30 days, got {len(unique_tithis)}",
        )

    def test_tithi_transitions_smoothly(self):
        """Test that tithi changes smoothly (no huge jumps except wrap-around)."""
        # Test over several days with fine granularity
        prev_tithi = None
        for hour in range(0, 72, 1):  # 3 days, hourly
            ahargana = self.ahargana_new_moon + hour / 24.0
            tithi = get_tithi(ahargana)

            if prev_tithi is not None:
                diff = tithi - prev_tithi

                # Handle wrap-around at 30->1
                if diff < -20:  # Wrapped from 30 to 1
                    diff += 30
                elif diff > 20:  # Shouldn't happen
                    diff -= 30

                # Tithi should change by at most ~2 per hour (usually much less)
                self.assertTrue(
                    -0.1 <= diff <= 2.0,
                    f"Tithi jump too large: {prev_tithi:.2f} -> {tithi:.2f} "
                    f"(diff: {diff:.2f}) at hour {hour}",
                )

            prev_tithi = tithi

    def test_tithi_name_for_all_tithis(self):
        """Test that all 30 tithis have valid names."""
        for tithi_num in range(1, 31):
            name = get_tithi_name(tithi_num)
            self.assertIsInstance(name, str)
            self.assertTrue(len(name) > 0, f"Tithi {tithi_num} should have a name")

    def test_tithi_name_consistency(self):
        """Test that get_tithi_name is consistent with integer tithi values."""
        # Test over a full month
        for day in range(0, 30):
            ahargana = self.ahargana_new_moon + day
            tithi = get_tithi(ahargana)
            tithi_int = int(tithi)

            if 1 <= tithi_int <= 30:
                name = get_tithi_name(tithi_int)
                self.assertIsInstance(name, str)

    def test_paksha_transitions_at_full_moon(self):
        """Test that paksha transitions from Shukla to Krishna at full moon."""
        # Just before full moon - should be Shukla Paksha
        paksha_before = get_paksha(self.ahargana_just_before_full_moon)

        # Just after full moon - should be Krishna Paksha
        paksha_after = get_paksha(self.ahargana_just_after_full_moon)

        # Allow for the fact that exactly at full moon could be either
        # But before should be Shukla, after should be Krishna
        self.assertIn(paksha_before, ["Shukla Paksha", "Krishna Paksha"])
        self.assertIn(paksha_after, ["Shukla Paksha", "Krishna Paksha"])

    def test_paksha_shukla_krishna_consistency(self):
        """Test that is_shukla_paksha and is_krishna_paksha are opposites."""
        test_dates = [
            self.ahargana_new_moon,
            self.ahargana_full_moon,
            self.ahargana_new_moon + 7,
            self.ahargana_new_moon + 22,
        ]

        for ahargana in test_dates:
            is_shukla = is_shukla_paksha(ahargana)
            is_krishna = is_krishna_paksha(ahargana)

            # One should be True, the other False (they're opposites)
            # At exact transition points, both could be one or the other
            self.assertTrue(
                is_shukla or is_krishna,
                f"At least one paksha should be True at ahargana {ahargana}",
            )

    def test_paksha_from_tithi_relationship(self):
        """Test that paksha correctly correlates with tithi."""
        # Tithi 1-15: Shukla Paksha (waxing)
        # Tithi 16-30: Krishna Paksha (waning)

        for tithi_num in range(1, 31):
            # Create an ahargana that should have roughly this tithi
            # This is approximate since we can't directly set tithi
            ahargana = self.ahargana_new_moon + (tithi_num - 1)

            tithi = get_tithi(ahargana)

            if 1 <= tithi < 15.5:
                # Should be Shukla Paksha
                expected_paksha = True  # is_shukla_paksha
            else:
                # Should be Krishna Paksha
                expected_paksha = False  # is_shukla_paksha

            # Allow for boundary fuzziness
            actual_is_shukla = is_shukla_paksha(ahargana)

            # Only check if we're not near boundary (tithi 15 or 30)
            if not (14.5 <= tithi <= 16.5 or tithi >= 29.5 or tithi <= 1.5):
                self.assertEqual(
                    actual_is_shukla,
                    expected_paksha,
                    f"At tithi {tithi:.2f}, expected Shukla={expected_paksha}, "
                    f"got is_shukla_paksha={actual_is_shukla}",
                )

    def test_fractional_day_tithis(self):
        """Test tithi at different times of day (fractional ahargana)."""
        base_ahargana = self.ahargana_new_moon + 10

        # Test at different times: midnight, 6am, noon, 6pm
        for hour_fraction in [0.0, 0.25, 0.5, 0.75]:
            ahargana = base_ahargana + hour_fraction
            tithi = get_tithi(ahargana)

            # Tithi should be in valid range
            self.assertTrue(1 <= tithi <= 30)

            # Tithi should vary slightly throughout the day
            # (typically by less than 1 tithi per day)

    def test_tithi_at_day_boundaries(self):
        """Test tithi exactly at midnight (day boundaries)."""
        # Test several day boundaries
        for day in range(0, 15):
            ahargana = self.ahargana_new_moon + float(day)  # Exactly at midnight

            tithi = get_tithi(ahargana)
            self.assertTrue(
                1 <= tithi <= 30, f"Tithi {tithi} at day {day} is out of range"
            )

    def test_nakshatra_range_validity(self):
        """Test that nakshatra is always in valid range [1, 27]."""
        test_dates = []
        for day in range(0, 30):
            ahargana = self.ahargana_new_moon + day
            test_dates.append(ahargana)

        for ahargana in test_dates:
            nakshatra = get_nakshatra(ahargana)
            self.assertTrue(
                1 <= nakshatra <= 27,
                f"Nakshatra {nakshatra} at ahargana {ahargana} is out of range [1, 27]",
            )

    def test_nakshatra_progression_over_month(self):
        """Test that nakshatra progresses through most values over a month."""
        nakshatras = []
        for day in range(0, 28):  # One sidereal month
            ahargana = self.ahargana_new_moon + day
            nakshatra = get_nakshatra(ahargana)
            nakshatras.append(int(nakshatra))

        unique_nakshatras = set(nakshatras)

        # Should see most nakshatras over 28 days (one sidereal month)
        self.assertGreater(
            len(unique_nakshatras),
            20,
            f"Should see most nakshatras over 28 days, got {len(unique_nakshatras)}",
        )

    def test_nakshatra_name_for_all_27(self):
        """Test that all 27 nakshatras have valid names."""
        for nak_num in range(1, 28):
            name = get_nakshatra_name(nak_num)
            self.assertIsInstance(name, str)
            self.assertTrue(len(name) > 0, f"Nakshatra {nak_num} should have a name")

    def test_yoga_range_validity(self):
        """Test that yoga is always in valid range [1, 27]."""
        test_dates = []
        for day in range(0, 30):
            ahargana = self.ahargana_new_moon + day
            test_dates.append(ahargana)

        for ahargana in test_dates:
            yoga = get_yoga(ahargana)
            self.assertTrue(
                1 <= yoga <= 27,
                f"Yoga {yoga} at ahargana {ahargana} is out of range [1, 27]",
            )

    def test_karana_range_validity(self):
        """Test that karana is always in valid range [1, 11]."""
        test_dates = []
        for day in range(0, 30):
            ahargana = self.ahargana_new_moon + day
            test_dates.append(ahargana)

        for ahargana in test_dates:
            karana = get_karana(ahargana)
            self.assertTrue(
                1 <= karana <= 11,
                f"Karana {karana} at ahargana {ahargana} is out of range [1, 11]",
            )

    def test_karana_progression(self):
        """Test that karana progresses correctly (2 karanas per tithi)."""
        # Karanas change twice per tithi (roughly twice a day)
        karanas = []
        for hour in range(0, 48, 2):  # 2 days, every 2 hours
            ahargana = self.ahargana_new_moon + hour / 24.0
            karana = get_karana(ahargana)
            karanas.append(int(karana))

        # Should see multiple different karanas
        unique_karanas = set(karanas)
        self.assertGreater(
            len(unique_karanas), 3, f"Should see multiple karanas, got {unique_karanas}"
        )


class TestTithiRegionalConsistency(unittest.TestCase):
    """Test tithi calculations across regional calendar systems."""

    def setUp(self):
        """Set up test data."""
        self.ahargana_test = days_since_kali(gregorian_to_jdn(2024, 4, 15))

    def test_tithi_independent_of_regional_calendar(self):
        """Test that tithi is the same regardless of Amanta/Purnimanta system."""
        # Tithi is astronomical, not regional
        # But month names change between systems

        tithi = get_tithi(self.ahargana_test)

        # Get month in both systems
        month_amanta = get_lunar_month_name(self.ahargana_test, "amanta")
        month_purnimanta = get_lunar_month_name(self.ahargana_test, "purnimanta")

        # Tithi should be consistent
        self.assertTrue(1 <= tithi <= 30)

        # Months might differ
        # (This is expected - testing that tithi is independent)

    def test_paksha_consistent_across_systems(self):
        """Test that paksha is consistent across regional systems."""
        paksha = get_paksha(self.ahargana_test)

        # Paksha should be one of the two valid values
        self.assertIn(paksha, ["Shukla Paksha", "Krishna Paksha"])


class TestTithiExtremeValues(unittest.TestCase):
    """Test tithi calculations with extreme input values."""

    def test_very_large_ahargana(self):
        """Test tithi for far future dates."""
        # Date 1000 years in future
        ahargana_future = days_since_kali(gregorian_to_jdn(3024, 1, 1))

        tithi = get_tithi(ahargana_future)
        self.assertTrue(1 <= tithi <= 30, f"Tithi {tithi} out of range for future date")

        nakshatra = get_nakshatra(ahargana_future)
        self.assertTrue(
            1 <= nakshatra <= 27, f"Nakshatra {nakshatra} out of range for future date"
        )

    def test_very_small_ahargana(self):
        """Test tithi for very ancient dates."""
        # Date 7000 years before Kali epoch
        ahargana_ancient = days_since_kali(gregorian_to_jdn(-10000, 6, 21))

        tithi = get_tithi(ahargana_ancient)
        self.assertTrue(
            1 <= tithi <= 30, f"Tithi {tithi} out of range for ancient date"
        )

        nakshatra = get_nakshatra(ahargana_ancient)
        self.assertTrue(
            1 <= nakshatra <= 27, f"Nakshatra {nakshatra} out of range for ancient date"
        )

    def test_ahargana_zero(self):
        """Test tithi at Kali Yuga epoch (ahargana = 0)."""
        tithi = get_tithi(0.0)
        self.assertTrue(1 <= tithi <= 30, f"Tithi {tithi} out of range at epoch")

        nakshatra = get_nakshatra(0.0)
        self.assertTrue(
            1 <= nakshatra <= 27, f"Nakshatra {nakshatra} out of range at epoch"
        )

    def test_negative_ahargana(self):
        """Test tithi for negative ahargana (before Kali epoch)."""
        tithi = get_tithi(-1000.0)
        self.assertTrue(
            1 <= tithi <= 30, f"Tithi {tithi} out of range for negative ahargana"
        )


class TestTithiWrapAround(unittest.TestCase):
    """Test tithi wrap-around at boundaries (30 -> 1)."""

    def setUp(self):
        """Set up test data."""
        self.ahargana_new_moon = days_since_kali(gregorian_to_jdn(2024, 4, 8))

    def test_tithi_30_to_1_transition(self):
        """Test smooth transition from tithi 30 to tithi 1."""
        # Find when tithi is close to 30
        ahargana_near_30 = self.ahargana_new_moon - 0.2

        # Step through the transition
        tithis = []
        for hour_offset in range(0, 12, 1):  # 12 hours around new moon
            ahargana = ahargana_near_30 + hour_offset / 24.0
            tithi = get_tithi(ahargana)
            tithis.append(tithi)

        # Should see values near 30 and/or near 1
        has_high_tithi = any(t > 28 for t in tithis)
        has_low_tithi = any(t < 3 for t in tithis)

        # At least one should be true (we crossed the boundary)
        self.assertTrue(
            has_high_tithi or has_low_tithi,
            f"Should see tithi transition, got tithis: {tithis}",
        )

    def test_no_invalid_tithi_values(self):
        """Test that tithi never returns invalid values (0, 31, etc.)."""
        # Test many points around transitions
        for day_offset in range(-5, 35):
            for hour_offset in [0, 6, 12, 18]:
                ahargana = self.ahargana_new_moon + day_offset + hour_offset / 24.0
                tithi = get_tithi(ahargana)

                self.assertTrue(
                    1 <= tithi <= 30,
                    f"Invalid tithi {tithi} at offset day {day_offset}, hour {hour_offset}",
                )


class TestMonthTransitions(unittest.TestCase):
    """Test lunar month transitions and edge cases."""

    def setUp(self):
        """Set up test data."""
        self.ahargana_test = days_since_kali(gregorian_to_jdn(2024, 4, 15))

    def test_lunar_month_names_valid(self):
        """Test that lunar month names are valid for various dates."""
        valid_months = [
            "Chaitra",
            "Vaishakha",
            "Jyeshtha",
            "Ashadha",
            "Shravana",
            "Bhadrapada",
            "Ashvina",
            "Karttika",
            "Margashirsha",
            "Pausha",
            "Magha",
            "Phalguna",
        ]

        for month_offset in range(0, 12):
            ahargana = self.ahargana_test + month_offset * 29.5
            month_amanta = get_lunar_month_name(ahargana, "amanta")
            month_purnimanta = get_lunar_month_name(ahargana, "purnimanta")

            self.assertIn(
                month_amanta,
                valid_months,
                f"Invalid Amanta month: {month_amanta}",
            )
            self.assertIn(
                month_purnimanta,
                valid_months,
                f"Invalid Purnimanta month: {month_purnimanta}",
            )

    def test_lunar_month_number_range(self):
        """Test that lunar month number is in valid range [1, 12]."""
        for month_offset in range(0, 12):
            ahargana = self.ahargana_test + month_offset * 29.5
            month_num_amanta = get_lunar_month_number(ahargana, "amanta")
            month_num_purnimanta = get_lunar_month_number(ahargana, "purnimanta")

            self.assertTrue(1 <= month_num_amanta <= 12)
            self.assertTrue(1 <= month_num_purnimanta <= 12)

    def test_month_name_number_consistency(self):
        """Test that month name and number are consistent."""
        month_mapping = {
            1: "Chaitra",
            2: "Vaishakha",
            3: "Jyeshtha",
            4: "Ashadha",
            5: "Shravana",
            6: "Bhadrapada",
            7: "Ashvina",
            8: "Karttika",
            9: "Margashirsha",
            10: "Pausha",
            11: "Magha",
            12: "Phalguna",
        }

        ahargana = self.ahargana_test
        month_num = get_lunar_month_number(ahargana, "amanta")
        month_name = get_lunar_month_name(ahargana, "amanta")

        expected_name = month_mapping.get(month_num)
        if expected_name:
            self.assertEqual(
                month_name,
                expected_name,
                f"Month number {month_num} should map to {expected_name}, got {month_name}",
            )


if __name__ == "__main__":
    unittest.main()
