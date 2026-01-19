"""
Surya-Siddhanta Moon Calculations
=================================

Implements the true longitude of the Moon (Candrasphuta).
"""

from .mean_motions import mean_longitude, Body
from .sine_table import get_jya, inverse_jya, RADIUS

# Manda Epicycle for Moon
# Chapter II, Verse 35: Circumference is 32 degrees
MANDA_CIRCUMFERENCE_MOON = 32.0


def mean_anomaly_moon(ahargana: float) -> float:
    """
    Calculate the mean anomaly of the Moon.
    Anomaly = Mean Moon - Mean Apogee
    """
    mean_moon = mean_longitude(Body.MOON, ahargana)
    mean_apogee = mean_longitude(Body.MOON_APSIS, ahargana)  # Apogee moves!

    # Note: Moon Apogee in SS moves forward.
    # Mean Longitude of Apogee is calculated normally.

    anomaly = mean_moon - mean_apogee
    return anomaly % 360.0


def true_longitude_moon(ahargana: float) -> float:
    """
    Calculate the true longitude of the Moon.
    Chapter II.
    """
    mean_moon = mean_longitude(Body.MOON, ahargana)
    mean_apogee = mean_longitude(Body.MOON_APSIS, ahargana)
    kendra = (mean_moon - mean_apogee) % 360.0

    # 1. Sine of Anomaly
    sin_kendra = get_jya(kendra)

    # 2. Equation of Center
    # Similar to Sun, but with circumference 32
    # term = (Circ/360) * sin(kendra) -> but in terms of Jya scaling
    # R * sin(correction) = (Circ/360) * (R * sin(kendra))

    term = (MANDA_CIRCUMFERENCE_MOON / 360.0) * sin_kendra
    correction_deg = inverse_jya(term)

    # 3. Apply Correction
    # Same logic as Sun: Subtractive for 0-180 Anomaly
    true_moon = mean_moon - correction_deg

    return true_moon % 360.0
