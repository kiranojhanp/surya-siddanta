"""
Surya-Siddhanta Planetary Calculations
======================================

Implements the true longitude of the five star-planets (Mars, Mercury, Jupiter, Venus, Saturn).
[Ch. II, v.29-55] Uses the 4-step correction process with both Manda and Sighra corrections.
"""

import math
from typing import Tuple
from .mean_motions import mean_longitude, Body, REVOLUTIONS
from ..core.constants import (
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
from ..core.sine_table import get_jya, get_kojya, inverse_jya, RADIUS

# ============================================================================
# Epicycle Circumferences (Manda - Slow)
# ============================================================================
# [Ch. II, v.34-38] Variable epicycle circumferences for the Manda correction
# Each planet has two values: Even (conjunction/opposition) and Odd (quadratures)
# The actual circumference varies with anomaly angle

# [Ch. II, v.34] Mars: Even = 75°, Odd = 72°
MANDA_CIRC_MARS = (75.0, 72.0)

# [Ch. II, v.34] Mercury: Even = 30°, Odd = 28°
MANDA_CIRC_MERCURY = (30.0, 28.0)

# [Ch. II, v.34] Jupiter: Even = 33°, Odd = 32°
MANDA_CIRC_JUPITER = (33.0, 32.0)

# [Ch. II, v.34] Venus: Even = 12°, Odd = 11°
MANDA_CIRC_VENUS = (12.0, 11.0)

# [Ch. II, v.34] Saturn: Even = 49°, Odd = 48°
MANDA_CIRC_SATURN = (49.0, 48.0)

# ============================================================================
# Epicycle Circumferences (Sighra - Fast)
# ============================================================================
# [Ch. II, v.36-38] Variable epicycle circumferences for the Sighra correction
# This accounts for Earth's orbital motion (outer planets) or the planet's
# orbit around the Sun (inner planets)

# [Ch. II, v.36] Mars: Even = 235°, Odd = 232°
SIGHRA_CIRC_MARS = (235.0, 232.0)

# [Ch. II, v.36] Mercury: Even = 133°, Odd = 132°
SIGHRA_CIRC_MERCURY = (133.0, 132.0)

# [Ch. II, v.36] Jupiter: Even = 70°, Odd = 72°
SIGHRA_CIRC_JUPITER = (70.0, 72.0)

# [Ch. II, v.36] Venus: Even = 262°, Odd = 260°
SIGHRA_CIRC_VENUS = (262.0, 260.0)

# [Ch. II, v.36] Saturn: Even = 39°, Odd = 40°
SIGHRA_CIRC_SATURN = (39.0, 40.0)


def get_variable_circumference(
    circ_even: float, circ_odd: float, anomaly_deg: float
) -> float:
    """
    Calculate the variable epicycle circumference based on anomaly.

    [Ch. II, v.38] The epicycle circumference varies with the anomaly angle:
    "Subtract the odd from the even; multiply the remainder by the sine of
    the anomaly; divide by radius; the quotient, subtracted from the even,
    gives the rectified circumference."

    Formula: C_effective = C_even - [(C_even - C_odd) × sin(anomaly)]

    This accounts for the elliptical shape of planetary orbits by varying
    the epicycle size based on position in the orbit.

    Args:
        circ_even: Circumference at conjunction/opposition (0° or 180°)
        circ_odd: Circumference at quadratures (90° or 270°)
        anomaly_deg: Current anomaly angle

    Returns:
        Effective circumference in degrees
    """
    # [Ch. II, v.38] Use Jya to get R × sin(anomaly)
    jya = abs(get_jya(anomaly_deg))
    diff = circ_even - circ_odd
    correction = (diff * jya) / RADIUS

    # The formula subtracts the correction from the even value
    # When C_odd > C_even (e.g., Jupiter Sighra), the difference is negative,
    # causing the correction to be added instead
    return circ_even - correction


def calculate_manda_equation(
    mean_long: float, apogee: float, circ_tuple: Tuple[float, float]
) -> float:
    """
    Calculate Manda equation (equation of center).

    [Ch. II, v.29-39] The Manda correction accounts for the elliptical orbit
    by adjusting the mean longitude based on the planet's distance from apogee.

    Steps:
    1. Calculate variable circumference based on anomaly
    2. Compute equation sine = (Circ / 360) × R sin(Anomaly)
    3. Convert to equation arc using inverse sine
    4. Apply sign: negative for 0°-180°, positive for 180°-360°

    Args:
        mean_long: Mean longitude of the planet
        apogee: Longitude of the planet's apogee
        circ_tuple: (Even, Odd) circumference values

    Returns:
        Correction in degrees (signed)
    """
    anomaly = (mean_long - apogee) % 360.0

    # [Ch. II, v.38] Step 1: Calculate variable circumference
    circ = get_variable_circumference(circ_tuple[0], circ_tuple[1], anomaly)

    # [Ch. II, v.36-37] Step 2: Calculate equation sine (Bhujaphala)
    # EqSine = (Circ / 360) × R sin(Anomaly)
    sin_kendra = get_jya(anomaly)
    eq_sine = (circ / 360.0) * sin_kendra

    # [Ch. II, v.38] Step 3: Convert sine to arc (Dhanus)
    correction = inverse_jya(eq_sine)

    # [Ch. II, v.44-45] Step 4: Apply sign based on anomaly quadrant
    # Subtract when anomaly is 0°-180° (moving from apogee to perigee)
    # Add when anomaly is 180°-360° (moving from perigee to apogee)
    if 0.0 <= anomaly < 180.0:
        return -correction
    else:
        return correction


def calculate_sighra_equation(
    planet_long: float, sighra_long: float, circ_tuple: Tuple[float, float]
) -> float:
    """
    Calculate Sighra equation (equation of conjunction).

    [Ch. II, v.40-43] The Sighra correction accounts for Earth's orbital motion
    (for outer planets) or the planet's heliocentric motion (for inner planets).
    This is the ancient Indian method of handling the dual-epicycle system.

    The algorithm uses vector geometry with the "variable hypotenuse" (Cala Karna):
    1. Calculate variable circumference based on Sighra anomaly
    2. Compute epicyclic components (Bhuja-phala, Koti-phala)
    3. Find variable hypotenuse: Karna = √[(R + Koti-phala)² + Bhuja-phala²]
    4. Calculate equation: arcsin[(Bhuja-phala × R) / Karna]

    Args:
        planet_long: Longitude of the planet (after Manda correction)
        sighra_long: Longitude of the Sighra point
                    (Sun for outer planets, planet's Sighra for inner)
        circ_tuple: (Even, Odd) circumference values for Sighra

    Returns:
        Correction in degrees (signed)
    """
    # [Ch. II, v.40] Sighra Anomaly (Sighra Kendra) = Sighra - Planet
    anomaly = (sighra_long - planet_long) % 360.0

    # [Ch. II, v.38] Step 1: Calculate variable circumference
    circ = get_variable_circumference(circ_tuple[0], circ_tuple[1], anomaly)

    # [Ch. II, v.41] Step 2: Calculate base trigonometric components
    # Bhuja (base) = R sin(Kendra)
    # Koti (upright) = R cos(Kendra)
    bhuja_jya = get_jya(anomaly)
    koti_jya = get_kojya(anomaly)

    # [Ch. II, v.41] Step 3: Calculate epicyclic components (Phala)
    # These represent the projection of the epicycle onto the line of sight
    # Bhuja-phala = (Circ / 360) × R sin(K)
    # Koti-phala = (Circ / 360) × R cos(K)
    bhuja_phala = (circ / 360.0) * bhuja_jya
    koti_phala = (circ / 360.0) * koti_jya

    # [Ch. II, v.42] Step 4: Calculate variable hypotenuse (Cala Karna)
    # This represents the effective distance from Earth to the planet
    # Karna = √[(R + Koti-phala)² + Bhuja-phala²]
    #
    # The sign of Koti-phala matters:
    # - Positive in quadrants where planet is closer (Capricorn side)
    # - Negative where planet is farther (Cancer side)
    karna_sq = (RADIUS + koti_phala) ** 2 + bhuja_phala**2
    karna = math.sqrt(karna_sq)

    # [Ch. II, v.43] Step 5: Calculate Sighra equation sine
    # EqSine = (Bhuja-phala × R) / Karna
    eq_sine = (bhuja_phala * RADIUS) / karna

    # [Ch. II, v.43] Step 6: Convert to arc angle
    correction = inverse_jya(eq_sine)

    # [Ch. II, v.44] Step 7: Sign determination
    # The correction follows the sign of Bhuja-phala (which tracks sin(anomaly))
    # Positive for 0°-180° (planet behind Sighra, correction pulls it forward)
    # Negative for 180°-360° (planet ahead of Sighra, correction pulls it back)
    # The inverse_jya function preserves this sign from eq_sine

    return correction


def true_longitude_planet(body: Body, ahargana: float) -> float:
    """
    Calculate true longitude (Sphuta) for star planets.

    [Ch. II, v.46-52] The text prescribes a sophisticated 4-step iterative process
    that applies partial corrections, recalculates, then applies full corrections.
    This accounts for the interaction between Manda and Sighra effects.

    The 4-step process:
    1. Apply half Manda correction to mean longitude → M1
    2. Apply half Sighra correction to M1 → M2
    3. Recalculate full Manda equation using M2, apply to mean → Mandasphuta
    4. Apply full Sighra equation to Mandasphuta → True longitude

    For inner planets (Mercury, Venus):
    - Mean position = Sun's mean longitude
    - Sighra = planet's own epicycle revolution

    For outer planets (Mars, Jupiter, Saturn):
    - Mean position = planet's own mean longitude
    - Sighra = Sun's mean longitude

    Args:
        body: The planet (Mars, Mercury, Jupiter, Venus, or Saturn)
        ahargana: Days since Kali Yuga epoch

    Returns:
        True longitude in degrees [0, 360)
    """
    # [Ch. II] Step 0: Identify planetary parameters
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

    # Get mean longitudes
    mean_pos = mean_longitude(mean_body, ahargana)
    sighra_pos = mean_longitude(sighra_source, ahargana)

    # [Ch. II, v.46-52] 4-Step Correction Process

    # [Ch. II, v.46] Step 1: Apply half Manda correction to mean longitude
    manda_eq_1 = calculate_manda_equation(mean_pos, apogee, manda_circ)
    m1 = mean_pos + (manda_eq_1 / 2.0)

    # [Ch. II, v.47] Step 2: Apply half Sighra correction to M1
    sighra_eq_1 = calculate_sighra_equation(m1, sighra_pos, sighra_circ)
    m2 = m1 + (sighra_eq_1 / 2.0)

    # [Ch. II, v.48] Step 3: Recalculate full Manda equation using M2
    # The text says: "From the mean place, corrected by the half-equations,
    # find the (full) equation and apply it to the original mean position"
    manda_eq_2 = calculate_manda_equation(m2, apogee, manda_circ)
    true_mean = mean_pos + manda_eq_2  # Mandasphuta (Manda-corrected position)

    # [Ch. II, v.49] Step 4: Apply full Sighra correction to Mandasphuta
    sighra_eq_2 = calculate_sighra_equation(true_mean, sighra_pos, sighra_circ)
    true_long = true_mean + sighra_eq_2

    return true_long % 360.0


def is_retrograde(body: Body, ahargana: float) -> bool:
    """
    Check if planet is in retrograde motion.

    [Ch. II, v.53-55] A planet appears to move backward (retrograde) when the
    Sighra anomaly falls within specific angular ranges. These ranges vary by
    planet based on their orbital characteristics and epicycle sizes.

    Retrograde motion occurs when:
    - Outer planets: Earth overtakes the slower-moving planet
    - Inner planets: The planet passes between Earth and Sun

    The text provides exact angular limits for each planet's retrograde zone.

    Args:
        body: The planet to check
        ahargana: Days since Kali Yuga epoch

    Returns:
        True if the planet is in retrograde motion, False otherwise
    """
    # Calculate true longitude of the planet
    true_planet = true_longitude_planet(body, ahargana)
    from .sun import true_longitude_sun

    true_sun = true_longitude_sun(ahargana)
    from .mean_motions import mean_longitude

    # Determine Sighra (conjunction) longitude based on planet type
    if body in [Body.MARS, Body.JUPITER, Body.SATURN]:
        # Outer planets: Sighra is Mean Sun
        sighra_long = mean_longitude(Body.SUN, ahargana)
    else:
        # Inner planets (Mercury, Venus): Sighra is their own revolution
        sighra_long = mean_longitude(body, ahargana)

    # [Ch. II, v.53] Calculate Sighra Kendra (Sighra - Planet)
    # This represents the angular separation between the Sighra point
    # and the true planet position
    kendra = (sighra_long - true_planet) % 360.0

    # [Ch. II, v.53] Exact retrograde angular ranges for each planet
    # Format: (start_angle, end_angle) in degrees
    retrograde_ranges = {
        Body.MERCURY: (144.0, 216.0),  # 72° range centered near 180°
        Body.VENUS: (168.0, 197.0),  # 29° narrow range (small epicycle)
        Body.MARS: (164.0, 196.0),  # 32° range
        Body.JUPITER: (180.0, 280.0),  # 100° range (slow motion)
        Body.SATURN: (115.0, 245.0),  # 130° range (slowest planet)
    }

    if body not in retrograde_ranges:
        return False

    low, high = retrograde_ranges[body]

    # Check if kendra falls within the retrograde range
    # All ranges are simple (don't wrap around 360°)
    if low <= high:
        return low <= kendra <= high
    else:
        # Handle wrap-around case (though none exist in this data)
        return kendra >= low or kendra <= high
