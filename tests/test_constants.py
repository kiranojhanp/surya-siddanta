"""Regression tests for constants taken from the Surya Siddhanta text.

Source values are from the Introduction tables in
``assets/surya_siddhanta_english_ocr.pdf``:

* Table B, p. x  — apogees at 499 AD
* Table E, p. xi — nodes at 499 AD

The tests pin the "According to the modern Surya Siddhanta" column.  The
OCR text layer (``assets/surya_siddhanta.txt``) misreads several digits, so
these checks intentionally use the printed values rather than the OCR.
"""

import unittest

from surya_siddhanta.core.constants import (
    APOGEE_JUPITER,
    APOGEE_MARS,
    APOGEE_MERCURY,
    APOGEE_SATURN,
    APOGEE_SUN,
    APOGEE_VENUS,
    DAYS_PER_MAHAYUGA,
    NODE_JUPITER,
    NODE_MARS,
    NODE_MERCURY,
    NODE_SATURN,
    NODE_VENUS,
    REV_JUPITER,
    REV_MARS,
    REV_MERCURY_SIGHRA,
    REV_MOON,
    REV_MOON_APSIS,
    REV_MOON_NODE,
    REV_SATURN,
    REV_SUN,
    REV_VENUS_SIGHRA,
    YEARS_PER_MAHAYUGA,
)


class TestMahayugaConstants(unittest.TestCase):
    """Fundamental revolution counts from Ch. I, vv. 29-33."""

    def test_mahayuga_length(self):
        self.assertEqual(YEARS_PER_MAHAYUGA, 4_320_000)
        self.assertEqual(DAYS_PER_MAHAYUGA, 1_577_917_828)

    def test_planetary_revolutions(self):
        self.assertEqual(REV_SUN, 4_320_000)
        self.assertEqual(REV_MOON, 57_753_336)
        self.assertEqual(REV_MARS, 2_296_832)
        self.assertEqual(REV_MERCURY_SIGHRA, 17_937_060)
        self.assertEqual(REV_JUPITER, 364_220)
        self.assertEqual(REV_VENUS_SIGHRA, 7_022_376)
        self.assertEqual(REV_SATURN, 146_568)
        self.assertEqual(REV_MOON_APSIS, 488_203)
        self.assertEqual(REV_MOON_NODE, 232_238)


class TestApsidesAndNodesTableBAndE(unittest.TestCase):
    """499 AD positions from Introduction Tables B and E.

    The printed page says 40°5' / 100°25' for the Mars/Saturn nodes; the
    OCR text layer incorrectly reads 40°6' / 100°26'.  These tests use the
    printed values.
    """

    def test_apogees_table_b(self):
        self.assertAlmostEqual(APOGEE_SUN, 77.0 + 14.0 / 60.0)
        self.assertAlmostEqual(APOGEE_MARS, 130.0 + 0.0 / 60.0)
        self.assertAlmostEqual(APOGEE_MERCURY, 220.0 + 26.0 / 60.0)
        self.assertAlmostEqual(APOGEE_JUPITER, 171.0 + 16.0 / 60.0)
        self.assertAlmostEqual(APOGEE_VENUS, 79.0 + 49.0 / 60.0)
        self.assertAlmostEqual(APOGEE_SATURN, 236.0 + 37.0 / 60.0)

    def test_nodes_table_e(self):
        self.assertAlmostEqual(NODE_MARS, 40.0 + 5.0 / 60.0)
        self.assertAlmostEqual(NODE_MERCURY, 20.0 + 44.0 / 60.0)
        self.assertAlmostEqual(NODE_JUPITER, 79.0 + 41.0 / 60.0)
        self.assertAlmostEqual(NODE_VENUS, 59.0 + 46.0 / 60.0)
        self.assertAlmostEqual(NODE_SATURN, 100.0 + 25.0 / 60.0)


if __name__ == "__main__":
    unittest.main()
