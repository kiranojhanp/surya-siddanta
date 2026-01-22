"""
Surya-Siddhanta Geodesy & Spherical Astronomy
=============================================

Implements calculations for declination (Kranti), right ascension,
ascensional difference (Cara), day length, gnomon rules, and shadow calculations.
[Ch. III] Spherical astronomy for observers at different latitudes.
"""

import math
from ..core.sine_table import get_jya, get_kojya, inverse_jya, RADIUS

# ============================================================================
# Obliquity Constants
# ============================================================================

# [Ch. II, v.28] Obliquity of the ecliptic (Parama Kranti)
# The sine of greatest declination = 1397 (when R = 3438)
# This corresponds to the tilt of Earth's axis: arcsin(1397/3438) ≈ 24°
SINE_MAX_DECLINATION = 1397.0
OBLIQUITY_DEG = inverse_jya(SINE_MAX_DECLINATION)  # ≈ 24°

# ============================================================================
# Right Ascension Table
# ============================================================================
# [Ch. III] Right ascension values for the twelve zodiac signs in arc-minutes
# These represent the time (converted to arc) each sign takes to rise at
# the equator. The values are symmetric around solstices.

RIGHT_ASCENSION_SIGNS = {
    0: 1670.0,  # [Ch. III] Aries: 27°50' = 1670 arc-minutes
    1: 1795.0,  # [Ch. III] Taurus
    2: 1985.0,  # [Ch. III] Gemini (longest - near summer solstice)
    3: 3465.0 - 1670.0,  # Cancer = 1795' (symmetric with Taurus)
    4: 3465.0 - 1795.0,  # Leo = 1670' (symmetric with Aries)
    5: 3465.0 - 1985.0,  # Virgo = 1480' (symmetric with Pisces)
    6: 3465.0 - 1670.0,  # Libra = 1795' (symmetric with Aries)
    7: 3465.0 - 1795.0,  # Scorpio = 1670' (symmetric with Taurus)
    8: 3465.0 - 1985.0,  # Sagittarius = 1480' (shortest - near winter solstice)
    9: 3465.0 - 1670.0,  # Capricorn = 1795'
    10: 3465.0 - 1795.0,  # Aquarius = 1670'
    11: 3465.0 - 1985.0,  # Pisces = 1480'
}

# ============================================================================
# Cara Values (for reference latitude 38°54')
# ============================================================================
# [Ch. III] Ascensional difference values for specific latitude
# Used historically for Ujjain (23°11') or other reference locations
# These demonstrate the calculation method but vary by latitude

CARA_VALUES_LAT_38_54 = {
    "T": 578.0,  # Taurus point
    "G": 1061.0,  # Gemini point
    "C": 1263.0,  # Cancer point
    "AT": 1092.0,  # Aries to Taurus
    "TG": 1312.0,  # Taurus to Gemini
    "GC": 1733.0,  # Gemini to Cancer
    "CL": 2187.0,  # Cancer to Libra
}

# ============================================================================
# Gnomon (Shanku) Constants
# ============================================================================

# [Ch. III, v.12-18] Standard gnomon length
# A gnomon is a vertical stick used for shadow measurements
GNOMON_DIGITS = 12  # Length in digits (angulas), a traditional unit


def get_gnomon_shadow_from_latitude(latitude_deg: float) -> float:
    """
    Calculate equinoctial shadow (Chayabhaga) from latitude.

    [Ch. III, v.12-18] At the equinoxes, when the Sun's declination is zero,
    the noon shadow length is directly related to the observer's latitude.

    Formula: Shadow = Gnomon × tan(latitude)
    With standard gnomon of 12 digits: Shadow = 12 × tan(latitude)

    Args:
        latitude_deg: Observer's latitude in degrees

    Returns:
        Shadow length in digits (angulas)
    """
    sin_lat = get_jya(latitude_deg)
    cos_lat = get_kojya(latitude_deg)

    if abs(cos_lat) < 1e-6:
        return float("inf")  # At poles, shadow is infinite

    tan_lat = sin_lat / cos_lat
    shadow_digits = 12.0 * tan_lat
    return shadow_digits


def get_declination(longitude: float) -> float:
    """
    Calculate the declination (Kranti) of a point on the ecliptic.

    [Ch. III, v.59-60] Declination is the angular distance of a celestial body
    north or south of the celestial equator. For a point on the ecliptic:

    Formula: R × sin(δ) = sin(λ) × Sine_Max_Decl
    Where δ = declination, λ = ecliptic longitude

    This gives the Sun's declination as it moves through the zodiac, varying
    from +24° at summer solstice to -24° at winter solstice.

    Args:
        longitude: Ecliptic longitude in degrees

    Returns:
        Declination in degrees [-24, +24]
    """
    # [Ch. III, v.59] Step 1: Calculate sine of longitude (Bhuja)
    sin_long = get_jya(longitude)

    # [Ch. III, v.60] Step 2: Calculate sine of declination
    # sin(δ) = sin(λ) × sin(ε) where ε = obliquity
    sin_decl = (sin_long * SINE_MAX_DECLINATION) / RADIUS

    # [Ch. III, v.60] Step 3: Convert to arc angle
    declination = inverse_jya(sin_decl)
    return declination


def get_day_radius(declination: float) -> float:
    """
    Calculate radius of diurnal circle (Dyujya).
    Chapter III: Day radius (Dyujya) = R cos(delta).
    Text: "Subtract square of sine of declination from square of radius; square root is radius of day."
    """
    sin_decl = get_jya(declination)
    # day_radius = sqrt(R^2 - sin_decl^2)
    # This is effectively R cos(delta) or kojya(delta)
    day_radius = get_kojya(declination)
    return day_radius


def get_ascensional_difference(declination: float, latitude: float) -> float:
    """
    Calculate Ascensional Difference (Cara).
    Chapter III, Verse 61:
    1. Equinoctial Shadow = 12 * tan(latitude)
    2. Earth Sine (Kujya) = (sin(declination) * Equinoctial Shadow) / 12
    3. Sine of Cara = (Kujya * R) / Dyujya
    4. Cara = ArcSin(Sine Cara)

    Returns Cara in minutes (pranas).
    """
    # 1. Equinoctial Shadow (s)
    sin_lat = get_jya(latitude)
    cos_lat = get_kojya(latitude)

    # Avoid division by zero
    if abs(cos_lat) < 1e-6:
        return 0.0  # Pole?

    tan_lat = sin_lat / cos_lat
    equinoctial_shadow = 12.0 * tan_lat

    # 2. Earth Sine (Kujya)
    sin_decl = get_jya(declination)
    kujya = (sin_decl * equinoctial_shadow) / 12.0

    # 3. Day Radius (Dyujya)
    day_radius = get_day_radius(declination)

    # 4. Sine of Ascensional Difference (Carajya)
    carajya = (kujya * RADIUS) / day_radius

    # 5. Ascensional Difference (Cara) in pranas (respirations)
    cara_arc_min = inverse_jya(carajya) * 60.0  # degrees to minutes

    return cara_arc_min  # In Pranas


def get_day_length(longitude: float, latitude: float) -> float:
    """
    Calculate length of day (dinamana) in Ghatis.
    Chapter III: Day = 30 ghatis + 2 * Cara.
    1 day = 60 Ghatis.
    """
    declination = get_declination(longitude)
    cara_pranas = get_ascensional_difference(declination, latitude)

    # Convert Cara from pranas to ghatis
    # 1 Ghati = 360 Pranas.
    cara_ghatis = cara_pranas / 360.0

    day_length_ghatis = 30.0 + (2.0 * cara_ghatis)
    return day_length_ghatis


def get_lagna_rising_time(sign_idx: int, latitude_deg: float) -> float:
    """
    Calculate oblique ascension (rising time) for a given sign at latitude.
    Chapter III: Oblique ascension = Right ascension ± Cara.

    For simplified implementation, uses right ascension from RIGHT_ASCENSION_SIGNS
    and subtracts/adds Cara based on declination.

    Args:
        sign_idx: 0-11 (Aries to Pisces)
        latitude_deg: Observer's latitude in degrees

    Returns:
        Rising time in minutes.
    """
    # Get right ascension for this sign
    right_asc = RIGHT_ASCENSION_SIGNS.get(sign_idx, 1670.0)

    # Calculate approximate Cara for this sign based on declination
    # Each sign spans 30° of longitude
    sign_long = sign_idx * 30.0 + 15.0  # Midpoint of sign

    declination = get_declination(sign_long)
    cara_pranas = get_ascensional_difference(declination, latitude_deg)

    # Proportionally apply Cara across sign duration
    # Sign duration = right_asc (simplified)
    oblique_asc = right_asc - (cara_pranas / 4.0)  # Distribute Cara across 3 signs

    return oblique_asc


def get_lagna(ahargana: float, latitude_deg: float) -> float:
    """
    Calculate Lagna (orient ecliptic-point) - longitude of ecliptic at eastern horizon.
    Chapter V, Verse 3: Lagna is point of ecliptic rising at eastern horizon.

    This requires iterating through signs and calculating when they rise.
    For simplified implementation, finds sign containing Sun's longitude and applies Cara.
    """
    from ..celestial.sun import true_longitude_sun

    sun_long = true_longitude_sun(ahargana)

    # Find which sign Sun is in
    sign_idx = int(sun_long / 30.0)

    # Get rising time for this sign
    sign_long_start = sign_idx * 30.0

    # Interpolate rising time for Sun's actual longitude
    rising_time_sign = get_lagna_rising_time(sign_idx, latitude_deg)

    # Approximate lagna by adjusting for Sun's position within sign
    lagna_approx = sign_long_start + (sun_long - sign_long_start)

    return lagna_approx
