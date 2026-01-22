import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import unittest
import math
from surya_siddhanta.time.conversions import days_since_kali
from surya_siddhanta.celestial.sun import true_longitude_sun, mean_anomaly_sun
from surya_siddhanta.celestial.moon import true_longitude_moon
from surya_siddhanta.celestial.planets import true_longitude_planet, Body
from surya_siddhanta.eclipses.eclipses import (
    get_earth_shadow_diameter,
    get_apparent_diameter_sun,
    get_apparent_diameter_moon,
)
from surya_siddhanta.geometry.geodesy import get_declination, get_day_length
from surya_siddhanta.calendar.calendar import get_tithi
from surya_siddhanta.core.utils import normalize_angle


class TestAdvanced(unittest.TestCase):
    def test_sun_max_equation(self):
        # Verify maximum equation of center for Sun
        # Circumference 14 deg. Max eqn approx (14/360) * 3438' = 133' = 2 deg 13 min.
        # Check at 90 degrees anomaly
        # We can simulate an anomaly of 90 by finding an ahargana where mean - apogee = 90
        # Or just mocking the input to the calculation function if it were exposed.
        # Instead, we sweep ahargana until anomaly is close to 90.

        # Approximate: Mean Motion Sun ~ 1 deg/day. Apogee ~ 77 deg.
        # Target Mean = 77 + 90 = 167.
        # Ahargana ~ 167 days.

        # Fine tune
        t = 167.0
        while True:
            anom = mean_anomaly_sun(t)
            if abs(anom - 90.0) < 0.5:
                break
            t += 0.1

        # Calculate True Longitude
        # True = Mean - Equation (for 0-180).
        # Equation = Mean - True
        # Since Anomaly ~ 90 (0-180), True < Mean.

        l_true = true_longitude_sun(t)
        # We need mean longitude to compare.
        # Import internally or duplicate logic
        from surya_siddhanta.celestial.mean_motions import mean_longitude, Body

        l_mean = mean_longitude(Body.SUN, t)

        eqn = normalize_angle(l_mean - l_true)
        # Should be around 2.2 - 2.3 degrees
        self.assertGreater(eqn, 2.0)
        self.assertLess(eqn, 2.5)

    def test_moon_max_equation(self):
        # Circumference 32 deg. Max eqn approx (32/360) * 3438' = 305' = 5 deg 5 min.

        # Sweep for anomaly 90
        t = 0.0
        # Moon moves ~13 deg/day.
        # Need anomaly 90.
        for i in range(30):
            t = float(i)
            # We access anomaly directly via helper
            from surya_siddhanta.celestial.moon import mean_anomaly_moon

            anom = mean_anomaly_moon(t)
            if abs(anom - 90.0) < 5.0:
                l_true = true_longitude_moon(t)
                from surya_siddhanta.celestial.mean_motions import mean_longitude, Body

                l_mean = mean_longitude(Body.MOON, t)
                eqn = normalize_angle(l_mean - l_true)

                # Should be around 5 degrees
                self.assertGreater(eqn, 4.8)
                self.assertLess(eqn, 5.3)
                break

    def test_planet_structure(self):
        # Smoke test for planetary calculation (Mars)
        t = 1000.0
        l_mars = true_longitude_planet(Body.MARS, t)
        self.assertIsInstance(l_mars, float)
        self.assertTrue(0 <= l_mars < 360)

    def test_eclipse_shadow(self):
        # Test Earth Shadow calculation
        # Standard values: Sun Motion ~ 60', Moon Motion ~ 790'
        # Shadow ~ 73-74'
        sun_motion = 59.13  # Mean
        moon_motion = 790.58  # Mean

        shadow = get_earth_shadow_diameter(sun_motion, moon_motion)
        # Expect ~ 73-74 arcmin (based on text example 73' 34")
        self.assertGreater(shadow, 70.0)
        self.assertLess(shadow, 80.0)

    def test_geodesy(self):
        # Obliquity ~ 24 deg
        # Declination at 90 deg longitude should be Obliquity
        decl = get_declination(90.0)
        self.assertAlmostEqual(decl, 24.0, delta=0.5)

        # Day length at equator (Lat 0) should be 30 ghatis
        day_len = get_day_length(90.0, 0.0)
        self.assertAlmostEqual(day_len, 30.0)


if __name__ == "__main__":
    unittest.main()
