"""
Surya-Siddhanta Sun Calculations
================================

Implements the true longitude of the Sun (Ravisphuta).
[Ch. II, v.29-45] Applies the Manda (slow epicycle) correction to convert
mean longitude to true longitude.
"""

from .mean_motions import mean_longitude, Body
from ..core.constants import APOGEE_SUN
from ..core.sine_table import get_jya, get_kojya, inverse_jya, RADIUS

# ============================================================================
# Sun Epicycle Parameters
# ============================================================================

# [Ch. II, v.34] Manda (slow) epicycle circumference for the Sun
# The circumference varies between even and odd quadrants:
# - Even quadrant (0°, 180°): 14°
# - Odd quadrant (90°, 270°): 13° 40' = 13.667°
# This models the slight asymmetry in the Sun's apparent motion.
MANDA_CIRCUMFERENCE_SUN_EVEN = 14.0  # At quadrant boundaries 0°, 180°
MANDA_CIRCUMFERENCE_SUN_ODD = 13.0 + (40.0 / 60.0)  # At 90°, 270° = 13.667°


def get_variable_circumference_sun(kendra: float) -> float:
    """
    Calculate the variable epicycle circumference for the Sun.

    [Ch. II, v.34, v.38] The epicycle circumference varies with the anomaly:
    - Maximum (14°) at even quadrant points (0°, 180°)
    - Minimum (13°40') at odd quadrant points (90°, 270°)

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
    diff = MANDA_CIRCUMFERENCE_SUN_EVEN - MANDA_CIRCUMFERENCE_SUN_ODD
    correction = (diff * jya) / RADIUS

    # Subtract correction from even value
    circumference = MANDA_CIRCUMFERENCE_SUN_EVEN - correction

    return circumference


def mean_anomaly_sun(ahargana: float) -> float:
    """
    Calculate the mean anomaly (Manda Kendra) of the Sun.

    [Ch. II, v.29] The anomaly is the angular distance between the Sun's
    mean position and its apogee. This determines how much correction to
    apply for the elliptical orbit (modeled as an epicycle).

    Formula: Anomaly = Mean Longitude - Apogee

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Mean anomaly in degrees [0, 360)
    """
    mean_sun = mean_longitude(Body.SUN, ahargana)
    anomaly = mean_sun - APOGEE_SUN
    return anomaly % 360.0


def true_longitude_sun(ahargana: float) -> float:
    """
    Calculate the true longitude (Sphuta) of the Sun.

    [Ch. II, v.29-45] Applies the Manda (slow epicycle) correction to account
    for the elliptical nature of Earth's orbit. The Sun appears to move slower
    near apogee (farthest point) and faster near perigee (nearest point).

    The algorithm follows these steps:
    1. Calculate mean longitude and anomaly (angle from apogee)
    2. Compute sine of the anomaly
    3. Calculate equation of center using epicycle circumference
    4. Convert sine of correction to arc (angular correction)
    5. Apply correction: subtract for 0°-180°, add for 180°-360°

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        True longitude in degrees [0, 360)
    """
    # [Ch. II, v.29] Step 1: Calculate mean position and anomaly
    mean_sun = mean_longitude(Body.SUN, ahargana)
    kendra = (mean_sun - APOGEE_SUN) % 360.0  # Manda Kendra (anomaly)

    # [Ch. II, v.35] Step 2: Calculate sine of anomaly (Bhujajya)
    # This represents the projection of the epicycle radius onto the line of sight
    sin_kendra = get_jya(kendra)

    # [Ch. II, v.34, v.39-40] Step 3: Calculate variable epicycle circumference
    # The circumference varies with anomaly: 14° at even quadrants, 13°40' at odd
    circumference = get_variable_circumference_sun(kendra)

    # [Ch. II, v.36-37] Step 3b: Calculate equation of center (Manda Phala)
    # The correction is proportional to the epicycle size and sine of anomaly
    #
    # Formula: correction_sine = (Circumference / 360) × sin(anomaly)
    #
    # This gives R × sin(correction_angle), where R = 3438
    # The epicycle circumference divided by 360° gives the radius ratio
    term = (circumference / 360.0) * sin_kendra

    # [Ch. II, v.38] Step 4: Convert sine to arc (Dhanus)
    # This transforms the sine value back to the angular correction amount
    # Using inverse sine: correction = arcsin(term / R)
    correction_deg = inverse_jya(term)

    # [Ch. II, v.44-45] Step 5: Apply correction with proper sign
    # v.44: "Motion is slower at apogee, faster at perigee"
    # v.45: For Sun and Moon, equation is subtracted when anomaly is 0°-180°
    #       (moving from apogee to perigee) and added when 180°-360°
    #
    # Physical interpretation:
    # - At apogee (anomaly ≈ 0°): Sun moves slowest, true < mean
    # - At perigee (anomaly ≈ 180°): Sun moves fastest, true > mean
    #
    # Sign convention matches example in text appendix:
    # Mean = 11s 20°, Apogee = 10s 9°, Anomaly ≈ 41° → correction is subtracted

    if kendra < 180.0:
        # First half orbit (apogee to perigee): subtract correction
        true_sun = mean_sun - correction_deg
    else:
        # Second half orbit (perigee to apogee): add correction
        true_sun = mean_sun + correction_deg

    return true_sun % 360.0
