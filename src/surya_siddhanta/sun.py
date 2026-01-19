"""
Surya-Siddhanta Sun Calculations
================================

Implements the true longitude of the Sun (Ravisphuta).
"""

from .mean_motions import mean_longitude, Body
from .constants import APOGEE_SUN
from .sine_table import get_jya, inverse_jya, RADIUS

# Manda (Slow) Epicycle for Sun
# Chapter II, Verse 34: Circumference is 14 degrees
MANDA_CIRCUMFERENCE_SUN = 14.0


def mean_anomaly_sun(ahargana: float) -> float:
    """
    Calculate the mean anomaly (Manda Kendra) of the Sun.
    Anomaly = Mean Longitude - Apogee
    """
    mean_sun = mean_longitude(Body.SUN, ahargana)
    anomaly = mean_sun - APOGEE_SUN
    return anomaly % 360.0


def true_longitude_sun(ahargana: float) -> float:
    """
    Calculate the true longitude (Sphuta) of the Sun.
    Chapter II, Verses 29-39 (Manda Correction).
    """
    mean_sun = mean_longitude(Body.SUN, ahargana)
    kendra = (mean_sun - APOGEE_SUN) % 360.0

    # 1. Calculate Sine of Anomaly (Bhujajya)
    sin_kendra = get_jya(kendra)

    # 2. Calculate Equation of Center (Manda Phala)
    # Formula: (Circumference * sin(anomaly)) / 360  (in degrees if using deg circumference)
    # The text says: "Multiply the base-sine by the epicycle circumference, and divide by 360;
    # the result is the equation of the orbit in minutes? No, result is arc on epicycle."
    # Then "convert to arc of orbit" -> result * 3438 / 3438 ? No, simpler formula often used.
    #
    # Exact text method:
    # "The result (of mult by circ and div by 360) is the bhujaphala (sine of the equation) in minutes."
    # Then convert sine to arc (Dhanus).

    # Step 2a: Sine of correction (Bhujaphala)
    # bhujaphala = (circumference * sin_kendra) / 360
    # Note: Text often uses circumference in degrees. 14 deg = 14*60 = 840 min.
    # Result is in minutes of sine amplitude.

    circ_min = MANDA_CIRCUMFERENCE_SUN * 60.0
    sine_correction = (circ_min * sin_kendra) / (
        360.0 * 60.0 / (2 * 3.14159)
    )  # Wait, 360 deg circle

    # Let's follow the standard interpretation:
    # Equation (radians) = (Circumference / 360) * sin(Anomaly)
    # But strictly using Sine Table units:
    # Correction_Sine = (Circumference_Deg * Sine_Val) / 360

    correction_sine_val = (MANDA_CIRCUMFERENCE_SUN * sin_kendra) / 360.0

    # 3. Convert Sine to Arc (Dhanus)
    # "The arc corresponding to that sine is the equation of the center in minutes."
    correction_arc_min = inverse_jya(
        correction_sine_val * RADIUS / (RADIUS)
    )  # Wait, dimensional check
    # If circ is degrees, result is degrees of sine?
    # Let's re-read the verse logic carefully or use the standard algorithm:
    # epicycle_radius = circumference / (2*pi) ? No, Indian method is ratio.
    # correction_sine = (circumference_deg / 360) * sin_kendra
    # This result is effectively "projection of epicycle radius on line of sight".
    #
    # Actually, the standard formula is:
    # correction (radians) ~ (r / R) * sin(M) where r is epicycle radius.
    # r/R = Circumference / 360
    # So: correction_arc = arcsin( (Circ/360) * sin(M) )
    #
    # Since we have `get_jya` returning R*sin(theta),
    # term = (Circ/360) * get_jya(kendra)
    # This term is R * sin(correction).
    # So correction = inverse_jya(term).

    term = (MANDA_CIRCUMFERENCE_SUN / 360.0) * sin_kendra
    correction_deg = inverse_jya(term)

    # 4. Apply Correction
    # Manda correction is negative for 0-180 (anomaly), positive for 180-360?
    # Let's check sign convention.
    # Anomaly = Mean - Apogee.
    # 0-180: Planet is ahead of apogee (moving from apogee to perigee).
    # Velocity is slowest at apogee. Mean moves faster than True?
    # Actually: True = Mean - Correction (0-180) is standard.
    # Let's verify with text.
    # "When anomaly is in first half (0-180) (Mesha etc.), equation is subtractive (Rina) for Moon,
    # additive (Dhana) for others? No."
    #
    # Verse 45: "In the case of the Sun and Moon, the equation is to be subtracted when anomaly is
    # in the six signs beginning with Libra (180-360), and added when in six beginning with Aries (0-180)."
    # Wait, Anomaly is counted from Apogee (Mandocca).
    # If Anomaly is 0-180 (Aries to Libra equivalent relative to Apogee):
    # Text says: "from Apogee".
    #
    # Let's re-read Verse 44:
    # "The motion of the planets is slower at the apogee... faster at the perigee."
    # If it is slower, True Longitude < Mean Longitude when leaving Apogee?
    # Yes. So correction should be subtractive in 0-180.
    #
    # But Verse 45 says "Additive in Aries (0-180)". This implies Anomaly might be defined differently?
    # Usually, Kendra = Longitude - Apogee.
    # If Longitude = 10, Apogee = 0 -> Kendra = 10.
    # True should be less than Mean. So subtractive.
    #
    # CONFLICT: Verse 45 says Additive.
    # Hypothesis: Verse 45 might refer to Anomaly defined as Apogee - Longitude?
    # Or "Signs beginning with Aries" refers to the Anomaly value itself.
    #
    # Let's check the Appendix Example in PDF:
    # Moon Mean = 11s 20deg. Apogee = 10s 9deg.
    # Anomaly = Mean - Apogee = 1s 11deg (approx 41 deg).
    # Result: Manda Equation is -8deg 20min (Subtracted).
    # So for Anomaly 41 deg (0-180), correction is SUBTRACTED.
    #
    # This contradicts "Additive in Aries" UNLESS "Aries" means something else or I misread Verse 45.
    # Or maybe the text says "Subtracted in Aries"?
    #
    # Let's trust the Example: Mean - Apogee -> 0..180 -> Subtract.
    # My sine logic: `inverse_jya` returns positive for 0-180 input.
    # So we should SUBTRACT the result.

    true_sun = mean_sun - correction_deg

    return true_sun % 360.0
