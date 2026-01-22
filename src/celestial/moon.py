"""
Surya-Siddhanta Moon Calculations
=================================

Implements the true longitude of the Moon (Candrasphuta).
[Ch. II, v.29-45] Applies the Manda (slow epicycle) correction similar to the Sun,
but with a larger epicycle circumference due to the Moon's elliptical orbit.
"""

from .mean_motions import mean_longitude, Body
from ..core.sine_table import get_jya, inverse_jya, RADIUS

# ============================================================================
# Moon Epicycle Parameters
# ============================================================================

# [Ch. II, v.35] Manda (slow) epicycle circumference for the Moon
# The circumference varies between even and odd quadrants:
# - Even quadrant (0°, 180°): 32°
# - Odd quadrant (90°, 270°): 31° 40' = 31.667°
# This is more than twice the Sun's epicycle, reflecting the Moon's
# more elliptical orbit and proximity to Earth
MANDA_CIRCUMFERENCE_MOON_EVEN = 32.0  # At quadrant boundaries 0°, 180°
MANDA_CIRCUMFERENCE_MOON_ODD = 31.0 + (40.0 / 60.0)  # At 90°, 270° = 31.667°


def get_variable_circumference_moon(kendra: float) -> float:
    """
    Calculate the variable epicycle circumference for the Moon.

    [Ch. II, v.35, v.38] The epicycle circumference varies with the anomaly:
    - Maximum (32°) at even quadrant points (0°, 180°)
    - Minimum (31°40') at odd quadrant points (90°, 270°)

    Formula: C = C_even - [(C_even - C_odd) × |sin(kendra)| / R]

    This interpolation uses the Bhuja (sine of anomaly) to smoothly
    transition between the even and odd values.

    Args:
        kendra: Anomaly (Manda Kendra) in degrees

    Returns:
        Interpolated circumference in degrees
    """
    # [Ch. II, v.38] Get the Bhuja (sine of anomaly) for interpolation
    jya = abs(get_jya(kendra))

    # [Ch. II, v.38] Calculate correction
    diff = MANDA_CIRCUMFERENCE_MOON_EVEN - MANDA_CIRCUMFERENCE_MOON_ODD
    correction = (diff * jya) / RADIUS

    # Subtract correction from even value
    circumference = MANDA_CIRCUMFERENCE_MOON_EVEN - correction

    return circumference


def mean_anomaly_moon(ahargana: float) -> float:
    """
    Calculate the mean anomaly of the Moon.

    [Ch. II, v.29] The anomaly is measured from the Moon's moving apogee.
    Unlike the Sun's apogee which moves very slowly, the Moon's apogee
    completes a full revolution every ~9 years (3232 days).

    Formula: Anomaly = Mean Moon - Mean Apogee

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Mean anomaly in degrees [0, 360)
    """
    mean_moon = mean_longitude(Body.MOON, ahargana)
    mean_apogee = mean_longitude(Body.MOON_APSIS, ahargana)

    # [Ch. I, v.35] Moon's apogee moves prograde (forward direction)
    # with 488,203 revolutions per Mahayuga. This motion must be
    # accounted for when calculating the anomaly.

    anomaly = mean_moon - mean_apogee
    return anomaly % 360.0


def true_longitude_moon(ahargana: float) -> float:
    """
    Calculate the true longitude of the Moon (Candrasphuta).

    [Ch. II, v.29-45] Applies the Manda (slow epicycle) correction using the
    same algorithm as the Sun, but with a larger epicycle circumference of 32°.

    The algorithm follows these steps:
    1. Calculate mean longitude and anomaly from moving apogee
    2. Compute sine of the anomaly
    3. Calculate equation of center using epicycle circumference
    4. Convert sine of correction to arc (angular correction)
    5. Apply correction: subtract for 0°-180°, add for 180°-360°

    Note: This is the first-order Manda correction. The full Surya Siddhanta
    algorithm includes additional refinements for the Moon's complex motion,
    but this single correction captures the primary elliptical inequality.

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        True longitude in degrees [0, 360)
    """
    # [Ch. II, v.29] Step 1: Calculate mean position and anomaly
    mean_moon = mean_longitude(Body.MOON, ahargana)
    mean_apogee = mean_longitude(Body.MOON_APSIS, ahargana)
    kendra = (mean_moon - mean_apogee) % 360.0  # Manda Kendra (anomaly)

    # [Ch. II, v.35] Step 2: Calculate sine of anomaly (Bhujajya)
    sin_kendra = get_jya(kendra)

    # [Ch. II, v.35, v.39-40] Step 3: Calculate variable epicycle circumference
    # The circumference varies with anomaly: 32° at even quadrants, 31°40' at odd
    circumference = get_variable_circumference_moon(kendra)

    # [Ch. II, v.36-37] Step 3b: Calculate equation of center (Manda Phala)
    # Formula: correction_sine = (Circumference / 360) × sin(anomaly)
    # With Moon's epicycle of 32°, the maximum correction is about ±5°
    term = (circumference / 360.0) * sin_kendra

    # [Ch. II, v.38] Step 4: Convert sine to arc (Dhanus)
    correction_deg = inverse_jya(term)

    # [Ch. II, v.44-45] Step 5: Apply correction
    # Same sign convention as the Sun:
    # - Subtract when anomaly is 0°-180° (moving from apogee to perigee)
    # - Add when anomaly is 180°-360° (moving from perigee to apogee)
    if kendra < 180.0:
        true_moon = mean_moon - correction_deg
    else:
        true_moon = mean_moon + correction_deg

    return true_moon % 360.0
