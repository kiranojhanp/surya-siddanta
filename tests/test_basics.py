import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import unittest
from surya_siddhanta.time.conversions import days_since_kali, gregorian_to_jdn
from surya_siddhanta.celestial.mean_motions import mean_longitude, Body
from surya_siddhanta.core.sine_table import get_jya, inverse_jya, RADIUS


class TestTime(unittest.TestCase):
    def test_epoch(self):
        # Kali Epoch: Feb 18, 3102 BCE -> JDN 588465.5
        jdn = gregorian_to_jdn(-3101, 2, 18)
        self.assertEqual(jdn, 588465.5)
        self.assertEqual(days_since_kali(jdn), 0.0)


class TestSineTable(unittest.TestCase):
    def test_cardinal_points(self):
        self.assertAlmostEqual(get_jya(0), 0.0)
        self.assertAlmostEqual(get_jya(90), RADIUS)
        self.assertAlmostEqual(get_jya(180), 0.0)
        self.assertAlmostEqual(get_jya(270), -RADIUS)
        self.assertAlmostEqual(get_jya(360), 0.0)

    def test_table_values(self):
        # Test first few values
        self.assertAlmostEqual(get_jya(3.75), 225.0)
        self.assertAlmostEqual(get_jya(7.5), 449.0)

    def test_interpolation(self):
        # Midpoint between 0 and 3.75 -> 1.875 deg
        # Linear: 0 + 0.5 * 225 = 112.5
        self.assertAlmostEqual(get_jya(1.875), 112.5)


class TestMeanMotions(unittest.TestCase):
    def test_sun_revolution(self):
        # 4,320,000 revs in 1,577,917,828 days
        # 1 day motion
        expected = (4320000 * 360) / 1577917828
        self.assertAlmostEqual(mean_longitude(Body.SUN, 1), expected)


if __name__ == "__main__":
    unittest.main()
