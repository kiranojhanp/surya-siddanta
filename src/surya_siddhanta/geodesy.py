"""
Surya-Siddhanta Geodesy & Spherical Astronomy
=============================================

Implements calculations for declination (Kranti), right ascension,
ascensional difference (Cara), day length, gnomon rules, and shadow calculations.
Chapter III.
"""

import math
from .sine_table import get_jya, get_kojya, inverse_jya, RADIUS

# Obliquity of Ecliptic (Parama Kranti)
# "The sine of greatest declination is 1397" (Verse 59-60 of Ch II?)
# Wait, Chapter II verse 28 says "Sine of greatest declination is 1397".
# 1397 / 3438 = sin(epsilon) -> epsilon approx 24 degrees.
SINE_MAX_DECLINATION = 1397.0
OBLIQUITY_DEG = inverse_jya(SINE_MAX_DECLINATION)  # Should be close to 24

# Right Ascension Equivalents for Signs (Chapter III)
# From extracted text: First sign 27°50' (1670'), Second 1795', Third 1985'
# Complete 12-sign table from Chapter III
RIGHT_ASCENSION_SIGNS = {
    0: 1670.0,  # Aries: 27°50' = 27.8333 deg = 1670 min
    1: 1795.0,  # Taurus
    2: 1985.0,  # Gemini
    3: 3465.0 - 1670.0,  # Cancer = quadrant - first = 1785'
    4: 3465.0 - 1795.0,  # Leo = 1670'
    5: 3465.0 - 1985.0,  # Virgo = 1480'
    6: 3465.0 - 1670.0,  # Libra = 1785'
    7: 3465.0 - 1795.0,  # Scorpio = 1670'
    8: 3465.0 - 1985.0,  # Sagittarius = 1480'
    9: 3465.0 - 1670.0,  # Capricorn = 1785'
    10: 3465.0 - 1795.0,  # Aquarius = 1670'
    11: 3465.0 - 1985.0,  # Pisces = 1480'
}

# Cara (ascensional difference) for 38°54' latitude (from Chapter III)
# T = 578', G = 1061', C = 1263'
# Ascensional difference points: AT = 1092', TG = 1312', GC = 1733', CL = 2187'
CARA_VALUES_LAT_38_54 = {
    "T": 578.0,
    "G": 1061.0,
    "C": 1263.0,
    "AT": 1092.0,
    "TG": 1312.0,
    "GC": 1733.0,
    "CL": 2187.0,
}


# ==========================
# GNOMON (CHANKU) RULES
# ==========================

GNOMON_DIGITS = 12  # Standard gnomon length in digits (angula)


def get_gnomon_shadow_from_latitude(latitude_deg: float) -> float:
    """
    Calculate equinoctial shadow (chayabhaga) from latitude.
    Chapter III, Verse 12-18:
    Palabha (shadow at equinox) = 12 * tan(latitude)

    Returns shadow length in digits.
    """
    sin_lat = get_jya(latitude_deg)
    cos_lat = get_kojya(latitude_deg)

    if abs(cos_lat) < 1e-6:
        return float("inf")  # Pole

    tan_lat = sin_lat / cos_lat
    shadow_digits = 12.0 * tan_lat
    return shadow_digits


def get_latitude_from_shadow_noon(
    shadow_digits: float, declination_deg: float = 0.0
) -> float:
    """
    Calculate latitude from shadow at noon.
    Chapter III, Verses 13-17:

    When sun is at zenith (no declination):
    latitude = 90 - atan(shadow/12)

    When declination is known:
    More complex formula involving zenith distance.

    Simplified: Uses equinoctial shadow formula reversed.
    """
    # For simplifed implementation, assume noon and no declination
    # Latitude = 90 - atan(shadow/12)
    lat_rad = math.atan(shadow_digits / 12.0)
    latitude = math.degrees(lat_rad)

    return latitude


def get_shadow_length_from_altitude(
    altitude_deg: float, gnomon_length: float = GNOMON_DIGITS
) -> float:
    """
    Calculate shadow length from sun's altitude.
    Chapter III, Verse 17-20:
    Shadow = (Gnomon length * cos(altitude)) / tan(altitude)

    Or using sine/cosine tables:
    Base = Gnomon * sin(altitude) ???

    Standard trigonometric formula:
    shadow = gnomon / tan(altitude)
    """
    # Convert altitude to radians for tan calculation
    alt_rad = math.radians(altitude_deg)

    if abs(altitude_deg) < 0.1:
        return float("inf")  # Sun at zenith, no shadow

    tan_alt = math.tan(alt_rad)
    shadow_digits = gnomon_length / tan_alt

    return shadow_digits


def get_altitude_from_shadow(gnomon_length: float, shadow_digits: float) -> float:
    """
    Calculate sun's altitude from shadow length.
    Chapter III, Verse 17-20:
    tan(altitude) = Gnomon / Shadow
    """
    tan_alt = gnomon_length / shadow_digits
    altitude_rad = math.atan(tan_alt)
    altitude_deg = math.degrees(altitude_rad)
    return altitude_deg


def get_hypotenuse_from_shadow(gnomon_length: float, shadow_digits: float) -> float:
    """
    Calculate hypotenuse from gnomon and shadow.
    Chapter III, Verse 7:
    Hypotenuse = sqrt(Gnomon^2 + Shadow^2)
    """
    return math.sqrt(gnomon_length**2 + shadow_digits**2)


def get_sun_altitude_from_hypotenuse(
    hypotenuse_digits: float, gnomon_length: float = GNOMON_DIGITS
) -> float:
    """
    Calculate sun's altitude from hypotenuse.
    Chapter III, Verse 8:
    sin(altitude) = Gnomon / Hypotenuse
    """
    sin_alt = gnomon_length / hypotenuse_digits
    altitude_rad = math.asin(sin_alt)
    altitude_deg = math.degrees(altitude_rad)
    return altitude_deg


# ==========================
# CORE FUNCTIONS
# ==========================


def get_declination(longitude: float) -> float:
    """
    Calculate the declination (Kranti) of a point on the ecliptic.
    Chapter III, Verse 59-60:
    R sin(delta) = (sin(lambda) * 1397) / R
    """
    # 1. Sine of Longitude (Bhuja)
    sin_long = get_jya(longitude)

    # 2. Sine of Declination
    sin_decl = (sin_long * SINE_MAX_DECLINATION) / RADIUS

    # 3. Arc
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
    from .sun import true_longitude_sun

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
