"""
Surya-Siddhanta Planetary Calculations
======================================

Implements the true longitude of the five star-planets (Mars, Mercury, Jupiter, Venus, Saturn).
Uses the 4-step correction process (Manda and Sighra).
"""

import math
from typing import Tuple
from .mean_motions import mean_longitude, Body, REVOLUTIONS
from .constants import (
    APOGEE_MARS,
    APOGEE_MERCURY,
    APOGEE_JUPITER,
    APOGEE_VENUS,
    APOGEE_SATURN,
    NODE_MARS,
    NODE_MERCURY,
    NODE_JUPITER,
    NODE_VENUS,
    NODE_SATURN,
)
from .sine_table import get_jya, get_kojya, inverse_jya, RADIUS

# Epicycle Circumferences (Degrees)
# Even (at Conjunction/Opposition) and Odd (at Quadratures)
# From Chapter II, Verses 34-37
MANDA_CIRC_MARS = (75.0, 72.0)
MANDA_CIRC_MERCURY = (30.0, 28.0)
MANDA_CIRC_JUPITER = (33.0, 32.0)
MANDA_CIRC_VENUS = (12.0, 11.0)
MANDA_CIRC_SATURN = (49.0, 48.0)

SIGHRA_CIRC_MARS = (235.0, 232.0)
SIGHRA_CIRC_MERCURY = (133.0, 132.0)
SIGHRA_CIRC_JUPITER = (70.0, 72.0)
SIGHRA_CIRC_VENUS = (262.0, 260.0)
SIGHRA_CIRC_SATURN = (39.0, 40.0)


def get_variable_circumference(
    circ_even: float, circ_odd: float, anomaly_deg: float
) -> float:
    """
    Calculate the variable epicycle circumference based on anomaly.
    Verse 38: "Subtract the odd from the even; multiply the remainder by the sine of the anomaly;
    divide by radius; the quotient, subtracted from the even, gives the rectified circumference."
    Wait, "sine of the anomaly" usually refers to `sin(anomaly)` but text implies `Bhujajya` (Rsin).

    Formula: C = C_even - ( (C_even - C_odd) * |sin(anomaly)| ) ?
    Using Radius scaling: C = C_even - ( (C_even - C_odd) * (R*|sin(A)|) / R )
    So yes, linear interpolation based on sine.
    """
    # Use Jya to get R*sin(anomaly)
    jya = abs(get_jya(anomaly_deg))
    diff = circ_even - circ_odd
    correction = (diff * jya) / RADIUS

    # Text says "subtracted from the even".
    # But for Jupiter Sighra: Even=70, Odd=72. Diff is negative? Or logic is "Diff = Even ~ Odd".
    # And "result added/subtracted".
    # Usually: C_eff = C_even - (C_even - C_odd) * |sin A|
    # If C_odd > C_even (Jupiter Sighra), (C_even - C_odd) is negative, so it adds.

    return circ_even - correction


def calculate_manda_equation(
    mean_long: float, apogee: float, circ_tuple: Tuple[float, float]
) -> float:
    """
    Calculate Manda Equation (Equation of Center).
    Returns correction in degrees.
    """
    anomaly = (mean_long - apogee) % 360.0

    # 1. Corrected Circumference
    circ = get_variable_circumference(circ_tuple[0], circ_tuple[1], anomaly)

    # 2. Equation Sine (Bhujaphala)
    # EqSine = (Circ / 360) * R sin(Anomaly)
    sin_kendra = get_jya(anomaly)
    eq_sine = (circ / 360.0) * sin_kendra

    # 3. Equation Arc
    correction = inverse_jya(eq_sine)

    # 4. Sign: Subtractive for 0-180 Anomaly
    if 0.0 <= anomaly < 180.0:
        return -correction
    else:
        return correction


def calculate_sighra_equation(
    planet_long: float, sighra_long: float, circ_tuple: Tuple[float, float]
) -> float:
    """
    Calculate Sighra Equation (Equation of Conjunction).
    Returns correction in degrees.

    Args:
        planet_long: The longitude of the planet (corrected mean).
        sighra_long: The longitude of the Sighra (Sun for outer planets, Planet-Sighra for inner).
    """
    # Sighra Anomaly (Sighra Kendra) = Sighra - Planet
    anomaly = (sighra_long - planet_long) % 360.0

    # 1. Corrected Circumference
    circ = get_variable_circumference(circ_tuple[0], circ_tuple[1], anomaly)

    # 2. Base Components
    # R sin(K), R cos(K)
    bhuja_jya = get_jya(anomaly)
    koti_jya = get_kojya(anomaly)

    # 3. Phala Components (Epicyclic components)
    # BhujaPhala = (Circ / 360) * R sin(K)
    # KotiPhala = (Circ / 360) * R cos(K)
    bhuja_phala = (circ / 360.0) * bhuja_jya
    koti_phala = (circ / 360.0) * koti_jya

    # 4. Variable Hypotenuse (Cala Karna)
    # Karna = Sqrt( (R + KotiPhala)^2 + BhujaPhala^2 )
    # Note: KotiPhala sign matters. `get_kojya` handles sign (pos for 270-90, neg for 90-270).
    # This matches "Add to radius in Capricorn... Subtract in Cancer".

    karna_sq = (RADIUS + koti_phala) ** 2 + bhuja_phala**2
    karna = math.sqrt(karna_sq)

    # 5. Sighra Equation Sine
    # EqSine = (BhujaPhala * R) / Karna
    eq_sine = (bhuja_phala * RADIUS) / karna

    # 6. Equation Arc
    correction = inverse_jya(eq_sine)

    # 7. Sign
    # The text implies direction based on anomaly quadrant.
    # Anomaly = Sighra - Planet.
    # If 0-180 (Sighra ahead), Planet needs to catch up?
    # Let's check logic:
    # If Sighra is 90 ahead. Planet sees Sighra at 90 deg.
    # Geometric shift pulls planet TOWARDS Sighra.
    # So correction adds to Planet Longitude.
    #
    # Let's check standard convention:
    # 0-90: Additive
    # 90-180: Additive
    # 180-270: Subtractive
    # 270-360: Subtractive
    #
    # My `inverse_jya` returns signed value based on `bhuja_phala` (which tracks `bhuja_jya` sign).
    # `bhuja_jya` (sin) is pos for 0-180, neg for 180-360.
    # So `correction` is pos for 0-180, neg for 180-360.
    # This matches "Additive in first half".

    return correction


def true_longitude_planet(body: Body, ahargana: float) -> float:
    """
    Calculate true longitude (Sphuta) for star planets.
    """
    # 0. Identify Parameters
    if body == Body.MARS:
        mean_body = Body.MARS
        manda_circ = MANDA_CIRC_MARS
        sighra_circ = SIGHRA_CIRC_MARS
        apogee = APOGEE_MARS
        sighra_source = Body.SUN  # Outer planet: Sighra is Mean Sun
    elif body == Body.MERCURY:
        mean_body = Body.SUN  # Inner planet: Mean is Sun
        manda_circ = MANDA_CIRC_MERCURY
        sighra_circ = SIGHRA_CIRC_MERCURY
        apogee = APOGEE_MERCURY
        sighra_source = Body.MERCURY  # Inner planet: Sighra is its own revolution
    elif body == Body.JUPITER:
        mean_body = Body.JUPITER
        manda_circ = MANDA_CIRC_JUPITER
        sighra_circ = SIGHRA_CIRC_JUPITER
        apogee = APOGEE_JUPITER
        sighra_source = Body.SUN
    elif body == Body.VENUS:
        mean_body = Body.SUN
        manda_circ = MANDA_CIRC_VENUS
        sighra_circ = SIGHRA_CIRC_VENUS
        apogee = APOGEE_VENUS
        sighra_source = Body.VENUS
    elif body == Body.SATURN:
        mean_body = Body.SATURN
        manda_circ = MANDA_CIRC_SATURN
        sighra_circ = SIGHRA_CIRC_SATURN
        apogee = APOGEE_SATURN
        sighra_source = Body.SUN
    else:
        raise ValueError(f"Body {body} is not a star planet")

    # Get Mean Longitudes
    mean_pos = mean_longitude(mean_body, ahargana)
    sighra_pos = mean_longitude(sighra_source, ahargana)

    # Special Handling for Inner Planets (Mercury, Venus):
    # Their "Mean Longitude" for Manda correction is the Sun's Mean.
    # Their "Sighra" is their own independent revolution.
    # This is handled by `mean_body` and `sighra_source` mapping above.

    # --- 4-Step Correction Process ---

    # Step 1: First Manda (Half)
    # Applied to Mean Longitude
    manda_eq_1 = calculate_manda_equation(mean_pos, apogee, manda_circ)
    m1 = mean_pos + (manda_eq_1 / 2.0)

    # Step 2: First Sighra (Half)
    # Applied to M1
    sighra_eq_1 = calculate_sighra_equation(m1, sighra_pos, sighra_circ)
    m2 = m1 + (sighra_eq_1 / 2.0)

    # Step 3: Second Manda (Full)
    # Applied to Mean Longitude? Or derived from M2?
    # Text: "From the mean place, corrected by the half-equation... find the (mean) equation."
    # So calculate equation using M2 as the input for anomaly.
    # Apply it to the ORIGINAL Mean Position.
    manda_eq_2 = calculate_manda_equation(m2, apogee, manda_circ)
    true_mean = mean_pos + manda_eq_2  # Mandasphuta

    # Step 4: Second Sighra (Full)
    # Applied to Mandasphuta
    sighra_eq_2 = calculate_sighra_equation(true_mean, sighra_pos, sighra_circ)
    true_long = true_mean + sighra_eq_2

    return true_long % 360.0


def is_retrograde(body: Body, ahargana: float) -> bool:
    """
    Check if planet is in retrograde motion.
    Chapter II, Verses 53-55:
    Planet becomes retrograde when Sighra Kendra exceeds certain limits.

    Exact retrograde limits from Verse 53:
    - Mercury: 144°-216°
    - Venus: 168°-197°
    - Mars: 164°-196°
    - Jupiter: 180°-280°
    - Saturn: 115°-245°
    """
    # Get true longitudes
    true_planet = true_longitude_planet(body, ahargana)
    from .sun import true_longitude_sun

    true_sun = true_longitude_sun(ahargana)
    from .mean_motions import mean_longitude

    # Determine Sighra (conjunction) longitude
    if body in [Body.MARS, Body.JUPITER, Body.SATURN]:
        # Outer planets: Sighra is Mean Sun
        sighra_long = mean_longitude(Body.SUN, ahargana)
    else:
        # Inner planets (Mercury, Venus): Sighra is their own revolution
        sighra_long = mean_longitude(body, ahargana)

    # Calculate Sighra Kendra (Sighra - Planet)
    kendra = (sighra_long - true_planet) % 360.0

    # Exact retrograde limits from Verse 53
    retrograde_ranges = {
        Body.MERCURY: (144.0, 216.0),
        Body.VENUS: (168.0, 197.0),
        Body.MARS: (164.0, 196.0),
        Body.JUPITER: (180.0, 280.0),
        Body.SATURN: (115.0, 245.0),
    }

    if body not in retrograde_ranges:
        return False

    low, high = retrograde_ranges[body]

    # Handle wrap-around for Jupiter (180°-280°) and Saturn (115°-245°)
    # These ranges cross 360°, so need special handling

    if low <= high:
        # Normal range (e.g., 164-196)
        return low <= kendra <= high
    else:
        # Range wraps around 0° (e.g., 180-280, 115-245)
        return kendra >= low or kendra <= high
