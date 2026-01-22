#!/usr/bin/env python3
"""
Performance and Stress Tests
=============================

Performance tests for computational efficiency and stress tests for
extreme input values and edge cases.

Tests include:
- Performance benchmarks for heavy calculations
- Stress tests with extreme values
- Boundary condition stress tests
- Error handling and robustness
"""

import unittest
import sys
import time
from math import isclose

# Add src to path for imports
sys.path.insert(0, "src")

from surya_siddhanta.time.conversions import (
    gregorian_to_jdn,
    days_since_kali,
    get_all_lunar_periodicities,
)
from surya_siddhanta.calendar.calendar import (
    get_tithi,
    get_nakshatra,
    get_yoga,
    get_karana,
    get_all_planet_rashis,
    format_planetary_positions,
)
from surya_siddhanta.astrology.lagna import get_lagna
from surya_siddhanta.time.eras import get_all_era_years


class TestPerformance(unittest.TestCase):
    """
    Performance tests to ensure calculations are efficient.
    """

    def setUp(self):
        """Set up test data."""
        self.ahargana_test = days_since_kali(gregorian_to_jdn(2024, 4, 15))

    def test_tithi_calculation_performance(self):
        """Test that tithi calculation is fast enough."""
        iterations = 1000

        start_time = time.time()
        for i in range(iterations):
            ahargana = self.ahargana_test + i
            _ = get_tithi(ahargana)
        end_time = time.time()

        elapsed = end_time - start_time
        per_calc = elapsed / iterations

        # Should complete 1000 calculations in under 5 seconds
        self.assertLess(
            elapsed,
            5.0,
            f"1000 tithi calculations took {elapsed:.2f}s (avg {per_calc * 1000:.2f}ms)",
        )

    def test_nakshatra_calculation_performance(self):
        """Test that nakshatra calculation is fast enough."""
        iterations = 1000

        start_time = time.time()
        for i in range(iterations):
            ahargana = self.ahargana_test + i
            _ = get_nakshatra(ahargana)
        end_time = time.time()

        elapsed = end_time - start_time

        # Should complete 1000 calculations in under 5 seconds
        self.assertLess(elapsed, 5.0)

    def test_planetary_positions_performance(self):
        """Test that planetary position calculations are efficient."""
        iterations = 100  # Fewer iterations as this is more complex

        start_time = time.time()
        for i in range(iterations):
            ahargana = self.ahargana_test + i
            _ = get_all_planet_rashis(ahargana)
        end_time = time.time()

        elapsed = end_time - start_time
        per_calc = elapsed / iterations

        # Should complete 100 calculations in under 10 seconds
        self.assertLess(
            elapsed,
            10.0,
            f"100 planetary calculations took {elapsed:.2f}s (avg {per_calc * 1000:.2f}ms)",
        )

    def test_lagna_calculation_performance(self):
        """Test that lagna calculation is efficient."""
        iterations = 100

        start_time = time.time()
        for i in range(iterations):
            ahargana = self.ahargana_test + i / 24.0  # Every hour
            _ = get_lagna(ahargana, 28.61, 77.21)  # Delhi coordinates
        end_time = time.time()

        elapsed = end_time - start_time

        # Should complete 100 calculations in under 5 seconds
        self.assertLess(elapsed, 5.0)

    def test_all_lunar_periodicities_performance(self):
        """Test that all lunar periodicity calculations are efficient."""
        iterations = 500

        start_time = time.time()
        for i in range(iterations):
            ahargana = self.ahargana_test + i
            _ = get_all_lunar_periodicities(ahargana)
        end_time = time.time()

        elapsed = end_time - start_time

        # Should complete 500 calculations in under 5 seconds
        self.assertLess(elapsed, 5.0)

    def test_era_conversions_performance(self):
        """Test that era conversions are efficient."""
        iterations = 1000

        start_time = time.time()
        for i in range(iterations):
            ahargana = self.ahargana_test + i
            _ = get_all_era_years(ahargana)
        end_time = time.time()

        elapsed = end_time - start_time

        # Should complete 1000 conversions in under 2 seconds
        self.assertLess(elapsed, 2.0)

    def test_batch_panchanga_calculation(self):
        """Test calculating Panchanga for an entire month."""
        # Calculate Panchanga for 30 days
        start_time = time.time()

        results = []
        for day in range(30):
            ahargana = self.ahargana_test + day
            panchanga = {
                "tithi": get_tithi(ahargana),
                "nakshatra": get_nakshatra(ahargana),
                "yoga": get_yoga(ahargana),
                "karana": get_karana(ahargana),
            }
            results.append(panchanga)

        end_time = time.time()
        elapsed = end_time - start_time

        # Should complete 30 days in under 1 second
        self.assertLess(
            elapsed, 1.0, f"30-day Panchanga calculation took {elapsed:.3f}s"
        )

        # Verify all results are valid
        self.assertEqual(len(results), 30)


class TestStressExtremeValues(unittest.TestCase):
    """
    Stress tests with extreme input values.
    """

    def test_very_large_ahargana(self):
        """Test with very large ahargana (far future)."""
        # 10,000 years in the future
        ahargana_future = days_since_kali(gregorian_to_jdn(12024, 1, 1))

        # Should not crash
        tithi = get_tithi(ahargana_future)
        nakshatra = get_nakshatra(ahargana_future)
        yoga = get_yoga(ahargana_future)

        # Should return valid values
        self.assertTrue(1 <= tithi <= 30)
        self.assertTrue(1 <= nakshatra <= 27)
        self.assertTrue(1 <= yoga <= 27)

    def test_very_small_ahargana(self):
        """Test with very small ahargana (distant past)."""
        # 10,000 years before Kali epoch
        ahargana_ancient = days_since_kali(gregorian_to_jdn(-13000, 1, 1))

        # Should not crash
        tithi = get_tithi(ahargana_ancient)
        nakshatra = get_nakshatra(ahargana_ancient)

        # Should return valid values
        self.assertTrue(1 <= tithi <= 30)
        self.assertTrue(1 <= nakshatra <= 27)

    def test_maximum_integer_ahargana(self):
        """Test with very large integer ahargana."""
        # Test with large value
        ahargana_huge = 10000000.0  # ~27,000 years after Kali epoch

        # Should handle without overflow
        try:
            tithi = get_tithi(ahargana_huge)
            self.assertTrue(1 <= tithi <= 30)
        except OverflowError:
            self.fail("Should handle large ahargana values")

    def test_negative_ahargana_extremes(self):
        """Test with large negative ahargana."""
        ahargana_very_negative = -5000000.0

        # Should handle without crashing
        try:
            tithi = get_tithi(ahargana_very_negative)
            self.assertTrue(1 <= tithi <= 30)
        except (ValueError, OverflowError):
            self.fail("Should handle large negative ahargana")

    def test_fractional_precision_limits(self):
        """Test with very small fractional differences."""
        base_ahargana = self.ahargana_test = days_since_kali(
            gregorian_to_jdn(2024, 4, 15)
        )

        # Test with microsecond precision
        ahargana1 = base_ahargana
        ahargana2 = base_ahargana + 1.0 / 86400.0  # 1 second
        ahargana3 = base_ahargana + 0.000001  # ~0.086 seconds

        # All should work without precision issues
        tithi1 = get_tithi(ahargana1)
        tithi2 = get_tithi(ahargana2)
        tithi3 = get_tithi(ahargana3)

        # All should be valid
        self.assertTrue(1 <= tithi1 <= 30)
        self.assertTrue(1 <= tithi2 <= 30)
        self.assertTrue(1 <= tithi3 <= 30)

    def test_rapid_date_transitions(self):
        """Test rapid transitions through multiple dates."""
        # Test 1000 consecutive days
        start_ahargana = days_since_kali(gregorian_to_jdn(2024, 1, 1))

        for day in range(1000):
            ahargana = start_ahargana + day
            tithi = get_tithi(ahargana)
            nakshatra = get_nakshatra(ahargana)

            # All should be valid
            self.assertTrue(1 <= tithi <= 30, f"Invalid tithi at day {day}")
            self.assertTrue(1 <= nakshatra <= 27, f"Invalid nakshatra at day {day}")


class TestBoundaryStress(unittest.TestCase):
    """
    Stress tests at critical boundaries.
    """

    def setUp(self):
        """Set up test data."""
        self.ahargana_test = days_since_kali(gregorian_to_jdn(2024, 4, 15))

    def test_tithi_boundaries_stress(self):
        """Stress test tithi at wrap-around boundaries."""
        # Test around new moon (tithi 30 -> 1 transition)
        ahargana_new_moon = days_since_kali(gregorian_to_jdn(2024, 4, 8))

        for hour in range(-24, 24):  # 48 hours around new moon
            ahargana = ahargana_new_moon + hour / 24.0
            tithi = get_tithi(ahargana)

            # Should always be valid
            self.assertTrue(
                1 <= tithi <= 30, f"Invalid tithi {tithi} at hour offset {hour}"
            )

    def test_nakshatra_boundaries_stress(self):
        """Stress test nakshatra transitions."""
        # Test over several days with fine granularity
        for hour in range(0, 72, 1):  # 3 days, hourly
            ahargana = self.ahargana_test + hour / 24.0
            nakshatra = get_nakshatra(ahargana)

            self.assertTrue(
                1 <= nakshatra <= 27, f"Invalid nakshatra {nakshatra} at hour {hour}"
            )

    def test_rashi_boundaries_stress(self):
        """Stress test rashi (zodiac sign) transitions."""
        # Test planetary positions over a month
        for day in range(60):  # 2 months
            ahargana = self.ahargana_test + day

            try:
                planets = get_all_planet_rashis(ahargana)

                # All planets should have valid rashis
                for planet, info in planets.items():
                    self.assertTrue(
                        0 <= info["rashi_index"] < 12,
                        f"{planet} has invalid rashi {info['rashi_index']} at day {day}",
                    )
            except Exception as e:
                self.fail(f"Failed at day {day}: {e}")

    def test_lagna_24_hour_cycle(self):
        """Stress test lagna through a complete 24-hour cycle."""
        # Test every minute for 24 hours
        for minute in range(0, 1440, 10):  # Every 10 minutes
            ahargana = self.ahargana_test + minute / 1440.0

            try:
                lagna_info = get_lagna(ahargana, 28.61, 77.21)  # Delhi

                self.assertTrue(
                    0 <= lagna_info["rashi_index"] < 12,
                    f"Invalid lagna at minute {minute}",
                )
            except Exception as e:
                self.fail(f"Failed at minute {minute}: {e}")

    def test_month_boundary_stress(self):
        """Stress test at lunar month boundaries."""
        # Test around new moon and full moon
        test_dates = [
            gregorian_to_jdn(2024, 4, 8),  # New moon
            gregorian_to_jdn(2024, 4, 23),  # Full moon
            gregorian_to_jdn(2024, 5, 8),  # Next new moon
        ]

        for jdn in test_dates:
            ahargana = days_since_kali(jdn)

            # Test ±12 hours around the date
            for hour_offset in range(-12, 13):
                test_ahargana = ahargana + hour_offset / 24.0

                tithi = get_tithi(test_ahargana)
                nakshatra = get_nakshatra(test_ahargana)

                self.assertTrue(1 <= tithi <= 30)
                self.assertTrue(1 <= nakshatra <= 27)


class TestRobustnessAndErrorHandling(unittest.TestCase):
    """
    Test robustness and error handling.
    """

    def test_zero_ahargana(self):
        """Test all functions with ahargana = 0 (Kali epoch)."""
        ahargana = 0.0

        # All should handle epoch gracefully
        tithi = get_tithi(ahargana)
        nakshatra = get_nakshatra(ahargana)
        yoga = get_yoga(ahargana)
        karana = get_karana(ahargana)
        eras = get_all_era_years(ahargana)

        # All should return valid values
        self.assertTrue(1 <= tithi <= 30)
        self.assertTrue(1 <= nakshatra <= 27)
        self.assertTrue(1 <= yoga <= 27)
        self.assertTrue(1 <= karana <= 11)
        self.assertEqual(eras["Kali Yuga"], 0)

    def test_exact_integer_ahargana(self):
        """Test with exact integer ahargana values."""
        for ahargana in [0.0, 1.0, 100.0, 1000.0, 10000.0]:
            tithi = get_tithi(ahargana)
            nakshatra = get_nakshatra(ahargana)

            self.assertTrue(1 <= tithi <= 30, f"Failed at ahargana {ahargana}")
            self.assertTrue(1 <= nakshatra <= 27, f"Failed at ahargana {ahargana}")

    def test_half_day_boundaries(self):
        """Test at exact half-day boundaries."""
        base = days_since_kali(gregorian_to_jdn(2024, 4, 15))

        for offset in [0.0, 0.5, 1.0, 1.5, 2.0]:
            ahargana = base + offset
            tithi = get_tithi(ahargana)

            self.assertTrue(1 <= tithi <= 30)

    def test_consistency_across_multiple_calls(self):
        """Test that multiple calls with same input give same result."""
        ahargana = days_since_kali(gregorian_to_jdn(2024, 4, 15))

        # Call multiple times
        results = []
        for _ in range(10):
            tithi = get_tithi(ahargana)
            results.append(tithi)

        # All should be identical
        self.assertEqual(len(set(results)), 1, "Results should be deterministic")

    def test_nearby_values_consistency(self):
        """Test that nearby ahargana values give reasonable results."""
        base = days_since_kali(gregorian_to_jdn(2024, 4, 15))

        # Test values very close together
        ahargana1 = base
        ahargana2 = base + 0.0001  # ~8.64 seconds

        tithi1 = get_tithi(ahargana1)
        tithi2 = get_tithi(ahargana2)

        # Should be very close (usually identical or very small diff)
        diff = abs(tithi2 - tithi1)
        self.assertLess(
            diff,
            0.1,
            f"Tithi should not change much in 8 seconds: {tithi1:.4f} vs {tithi2:.4f}",
        )


class TestMemoryAndResourceUsage(unittest.TestCase):
    """
    Test memory usage and resource efficiency.
    """

    def test_large_batch_calculation(self):
        """Test calculating a large number of dates."""
        # Calculate for entire year (365 days)
        start_ahargana = days_since_kali(gregorian_to_jdn(2024, 1, 1))

        results = []
        for day in range(365):
            ahargana = start_ahargana + day
            result = {
                "tithi": get_tithi(ahargana),
                "nakshatra": get_nakshatra(ahargana),
                "yoga": get_yoga(ahargana),
            }
            results.append(result)

        # All should be valid
        self.assertEqual(len(results), 365)

        for i, result in enumerate(results):
            self.assertTrue(1 <= result["tithi"] <= 30, f"Invalid tithi at day {i}")
            self.assertTrue(
                1 <= result["nakshatra"] <= 27, f"Invalid nakshatra at day {i}"
            )

    def test_repeated_complex_calculations(self):
        """Test repeated complex calculations."""
        ahargana = days_since_kali(gregorian_to_jdn(2024, 4, 15))

        # Repeat 100 times
        for _ in range(100):
            _ = get_all_planet_rashis(ahargana)
            _ = get_all_lunar_periodicities(ahargana)
            _ = get_lagna(ahargana, 28.61, 77.21)

        # Should complete without issues


if __name__ == "__main__":
    # Run with verbosity
    unittest.main(verbosity=2)
