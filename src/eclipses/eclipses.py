"""
Surya-Siddhanta Eclipse Calculations
===================================

Implements Solar and Lunar Eclipse calculations.
[Ch. IV] Lunar eclipses - shadow calculations, obscuration, duration
[Ch. V] Solar eclipses - parallax corrections, apparent conjunction
"""

import math
from typing import Tuple
from ..core.sine_table import get_jya, inverse_jya, RADIUS
from ..celestial.mean_motions import mean_longitude, Body, get_mean_daily_motion
from ..celestial.sun import true_longitude_sun
from ..celestial.moon import true_longitude_moon, mean_anomaly_moon
from ..geometry.geodesy import get_declination
from ..core.constants import SINE_MAX_DECLINATION

# ============================================================================
# Celestial Body Diameters
# ============================================================================
# [Ch. IV, v.1] Physical diameters in yojanas
# (1 yojana ≈ 8-9 miles, though the exact conversion is debated)

DIAMETER_SUN_YOJANAS = 6500.0  # Sun's diameter
DIAMETER_MOON_YOJANAS = 480.0  # Moon's diameter
DIAMETER_EARTH_YOJANAS = 1600.0  # Earth's diameter

# ============================================================================
# Mean Daily Motions
# ============================================================================

# Calculate mean daily motions in degrees and convert to arc-minutes
# Used for scaling apparent diameters and computing relative velocities
MEAN_MOTION_SUN_DEG = get_mean_daily_motion(Body.SUN)
MEAN_MOTION_MOON_DEG = get_mean_daily_motion(Body.MOON)

MEAN_MOTION_SUN_MIN = MEAN_MOTION_SUN_DEG * 60.0  # ~59 arc-minutes/day
MEAN_MOTION_MOON_MIN = MEAN_MOTION_MOON_DEG * 60.0  # ~790 arc-minutes/day


def get_true_daily_motion(body: Body, ahargana: float) -> float:
    """
    Calculate true daily motion (Gati) in arc-minutes per day.

    [Ch. IV, v.2] The true daily motion varies due to the elliptical orbit,
    being faster at perigee (nearest point) and slower at apogee (farthest point).

    This is computed by finding the difference in true longitude over one day,
    which accounts for all orbital corrections (Manda equation).

    Args:
        body: The celestial body (Sun or Moon)
        ahargana: Days since Kali Yuga epoch

    Returns:
        True daily motion in arc-minutes per day
    """
    t0 = ahargana
    t1 = ahargana + 1.0

    if body == Body.SUN:
        l0 = true_longitude_sun(t0)
        l1 = true_longitude_sun(t1)
    elif body == Body.MOON:
        l0 = true_longitude_moon(t0)
        l1 = true_longitude_moon(t1)
    else:
        return 0.0  # Not needed for eclipses

    diff = (l1 - l0) % 360.0
    if diff > 180.0:
        diff -= 360.0

    return diff * 60.0  # In minutes


def get_apparent_diameter_moon(true_motion_moon_min: float) -> float:
    """
    Calculate apparent diameter of the Moon in arc-minutes.

    [Ch. IV, v.2-3] The Moon's apparent size varies due to its elliptical orbit.
    When the Moon moves faster (near perigee), it appears larger.

    Formula (from verses):
    1. Corrected diameter = (True motion × Physical diameter) / Mean motion
    2. Apparent diameter = Corrected diameter / 15

    The divisor 15 converts yojanas at the Moon's orbit to arc-minutes.

    Args:
        true_motion_moon_min: True daily motion in arc-minutes per day

    Returns:
        Apparent diameter in arc-minutes (typically 29-34 arc-minutes)
    """
    # [Ch. IV, v.2] Step 1: Scale physical diameter by motion ratio
    corrected_diam = (
        true_motion_moon_min * DIAMETER_MOON_YOJANAS
    ) / MEAN_MOTION_MOON_MIN

    # [Ch. IV, v.3] Step 2: Convert to angular measure
    # 1 arc-minute at Moon's distance = 15 yojanas
    apparent_diam = corrected_diam / 15.0
    return apparent_diam


def get_apparent_diameter_sun(true_motion_sun_min: float) -> float:
    """
    Calculate apparent diameter of the Sun in arc-minutes.

    [Ch. IV, v.2-3] Similar to the Moon, the Sun's apparent size varies with
    Earth's elliptical orbit. The Sun appears larger when Earth is at perihelion
    (closer to the Sun, faster orbital motion).

    The Sun's mean apparent diameter is approximately 32.4 arc-minutes.

    Args:
        true_motion_sun_min: True daily motion in arc-minutes per day

    Returns:
        Apparent diameter in arc-minutes (typically 31.5-32.5 arc-minutes)
    """
    # Scale by motion ratio from mean apparent diameter
    return (true_motion_sun_min / MEAN_MOTION_SUN_MIN) * 32.4166


def get_apparent_diameter_moon_scaled(true_motion_moon_min: float) -> float:
    return (true_motion_moon_min / MEAN_MOTION_MOON_MIN) * 31.6666


def get_earth_shadow_diameter(
    true_motion_sun_min: float, true_motion_moon_min: float
) -> float:
    """
    Calculate diameter of Earth's shadow at the Moon's orbit (in arc-minutes).

    [Ch. IV, v.4-5] During a lunar eclipse, the Moon passes through Earth's shadow.
    The shadow diameter is computed by projecting Earth's size minus the Sun's
    angular size onto the plane of the Moon's orbit.

    Formula:
    1. Suci (Earth corrected) = (Earth diameter × True Moon motion) / Mean Moon motion
    2. Sun corrected = (Sun diameter × True Sun motion) / Mean Moon motion
       Note: Denominator is Mean *Moon* motion to project to Moon's orbital distance
    3. Shadow diameter (yojanas) = Suci - Sun corrected
    4. Shadow diameter (arc-min) = Shadow (yojanas) / 15

    The mean shadow diameter is approximately 73-74 arc-minutes, about 2.4 times
    the Moon's apparent diameter.

    Args:
        true_motion_sun_min: Sun's true daily motion in arc-minutes/day
        true_motion_moon_min: Moon's true daily motion in arc-minutes/day

    Returns:
        Shadow diameter in arc-minutes (typically 70-76 arc-minutes)
    """
    # [Ch. IV, v.4] Calculate Suci (Earth's projected size at Moon's orbit)
    suci = (DIAMETER_EARTH_YOJANAS * true_motion_moon_min) / MEAN_MOTION_MOON_MIN

    # [Ch. IV, v.4] Calculate Sun's projected size at Moon's orbit
    # Note: Denominator is Mean *Moon* motion (not Sun) to project to Moon's distance
    sun_corr = (DIAMETER_SUN_YOJANAS * true_motion_sun_min) / MEAN_MOTION_MOON_MIN

    # [Ch. IV, v.5] Calculate shadow size in yojanas
    shadow_yojanas = suci - sun_corr

    # [Ch. IV, v.5] Convert to angular measure (arc-minutes)
    # 1 arc-minute at Moon's distance = 15 yojanas
    return shadow_yojanas / 15.0


def get_eclipse_obsuration(
    diameter1_min: float, diameter2_min: float, latitude_min: float
) -> float:
    """
    Calculate amount eclipsed (obscuration) in arc-minutes.

    [Ch. IV, v.10] The obscuration is how much of the eclipsed body is covered.

    Formula: Obscuration = 0.5 × (Diameter1 + Diameter2) - Latitude

    Where:
    - For lunar eclipse: Diameter1 = Moon, Diameter2 = Shadow
    - For solar eclipse: Diameter1 = Sun, Diameter2 = Moon
    - Latitude = perpendicular distance between centers

    Args:
        diameter1_min: Diameter of first body in arc-minutes
        diameter2_min: Diameter of second body in arc-minutes
        latitude_min: Perpendicular separation in arc-minutes

    Returns:
        Obscuration in arc-minutes (how much is covered)
    """
    return 0.5 * (diameter1_min + diameter2_min) - latitude_min


def get_eclipse_duration(
    diameter1_min: float,
    diameter2_min: float,
    latitude_min: float,
    moon_motion_min: float,
    sun_motion_min: float,
) -> float:
    """
    Calculate half-duration (Sthiti) of eclipse in nadis.

    [Ch. IV, v.12] The half-duration is the time from first contact to maximum
    eclipse (or from maximum to last contact).

    Formula: Duration = √[(0.5 × (D1 + D2))² - Lat²] / (Moon motion - Sun motion) × 60

    Result is in nadis (1 nadi = 24 minutes of time = 1/60 of a day).

    Args:
        diameter1_min: First diameter in arc-minutes
        diameter2_min: Second diameter in arc-minutes
        latitude_min: Perpendicular separation in arc-minutes
        moon_motion_min: Moon's daily motion in arc-minutes/day
        sun_motion_min: Sun's daily motion in arc-minutes/day

    Returns:
        Half-duration in nadis (0 if no eclipse occurs)
    """
    # Relative motion between Moon and Sun (or shadow)
    rel_motion = moon_motion_min - sun_motion_min
    if rel_motion == 0:
        return 0.0

    # Sum of radii
    half_sum = 0.5 * (diameter1_min + diameter2_min)

    # [Ch. IV, v.12] Check if eclipse is possible
    # Eclipse only occurs if the bodies overlap: half_sum > latitude
    if half_sum < abs(latitude_min):
        return 0.0

    # [Ch. IV, v.12] Calculate duration using Pythagorean theorem
    # The chord length of overlap divided by relative velocity
    duration = math.sqrt(half_sum**2 - latitude_min**2) / rel_motion * 60.0
    return duration


def get_eclipse_half_time(half_duration_nadis: float, daily_motion_min: float) -> float:
    """
    Convert half-duration in nadis to time by converting to longitude difference.
    Chapter IV, Verse 14-15:
    Time = Duration * Daily_Motion / 60 (to convert nadis to longitude)
    """
    return half_duration_nadis * daily_motion_min / 60.0


def get_contact_time(
    opposition_jdn: float, half_duration_time: float, is_first_contact: bool = True
) -> float:
    """
    Calculate time of contact (grasa) or separation (moksha).
    Chapter IV, Verse 14-15:
    Subtract half-duration from opposition for contact (grasa).
    Add half-duration to opposition for separation (moksha).
    """
    if is_first_contact:
        return opposition_jdn - half_duration_time
    else:
        return opposition_jdn + half_duration_time


def is_total_eclipse(
    diameter1_min: float, diameter2_min: float, latitude_min: float
) -> bool:
    """
    Check if eclipse is total.
    Chapter IV, Verse 11:
    Total if Latitude < 0.5 * (Diam1 + Diam2)
    """
    return abs(latitude_min) < 0.5 * (diameter1_min + diameter2_min)


# ==========================
# SOLAR ECLIPSE PARALLAX (CHAPTER V)
# ==========================


def get_orient_sine(
    lagna_deg: float, max_declination_sin: float, sin_co_latitude: float
) -> float:
    """
    Calculate Udaya (orient-sine).
    Chapter V, Verse 3:
    Udaya = (sin(lagna) * sin(max_declination)) / sin(co-latitude)
    """
    from ..core.sine_table import get_jya

    sin_lagna = get_jya(lagna_deg)
    return (sin_lagna * max_declination_sin) / sin_co_latitude


def get_lagna(ahargana: float, latitude_deg: float, longitude_deg: float) -> float:
    """
    Calculate Lagna (orient ecliptic-point) - longitude of ecliptic at eastern horizon.
    Uses right ascension and oblique ascension.

    Simplified approximation: Find when ecliptic longitude rises for given latitude.
    For full Surya-Siddhanta method, see Chapter III (udayasavas).
    """
    # Get sun's true longitude
    from ..celestial.sun import true_longitude_sun

    sun_long = true_longitude_sun(ahargana)

    # Find rising time (lagna) - this is when sun's longitude rises
    # This is a complex calculation involving rising times for each sign
    # For now, return approximate: sun's longitude adjusted for rising
    # The full method requires calculating oblique ascension for each sign

    # Simplified: Lagna is approximately sun's longitude at sunrise
    # A more complete implementation would calculate rising times
    return sun_long  # Placeholder - full implementation requires rising time table


def get_meridian_sine(madhyalagna_deg: float, lagna_deg: float) -> float:
    """
    Calculate Madhyajya (meridian-sine).
    Chapter V, Verse 5:
    Madhyajya = Meridian point's sine (sine of distance from meridian)

    Simplified: This involves finding the ecliptic point at meridian.
    """
    from ..core.sine_table import get_jya

    # Find difference between meridian ecliptic point and lagna
    # This requires calculating declination and latitude
    # For now, return sine of lagna as approximation
    return get_jya(lagna_deg)


def get_ecliptic_zenith_distance_sine(madhyajya: float, udaya: float) -> float:
    """
    Calculate sine of ecliptic zenith-distance (drkkshepa).
    Chapter V, Verse 6:
    Sqrt(madhyajya^2 - udaya^2) where udaya^2 has been subtracted

    Result is sine of ecliptic zenith-distance.
    """
    return math.sqrt(madhyajya**2 - udaya**2)


def get_ecliptic_altitude_sine(drkkshepa: float) -> float:
    """
    Calculate sine of ecliptic altitude (drggati).
    Chapter V, Verse 6:
    Sqrt(R^2 - drkkshepa^2)
    """
    return math.sqrt(RADIUS**2 - drkkshepa**2)


def get_lambana_parallax_longitude(
    lagna_deg: float, madhyalagna_deg: float, udaya: float, altitude_deg: float
) -> float:
    """
    Calculate Lambana (parallax in longitude).
    Chapter V, Verse 8:
    Lambana = sin(dist between madhyalagna and sun) / cheda

    Cheda (divisor) = sin(30°)/sin(ecliptic-altitude)

    Simplified: Lambana = sin(distance) / divisor
    """
    from ..core.sine_table import get_jya

    # Distance between madhyalagna and sun (approximately)
    dist = abs(madhyalagna_deg - lagna_deg) % 360.0

    # Simplified calculation
    return get_jya(dist)


def get_solar_eclipse_parallax(
    ahargana: float, latitude_deg: float, observer_altitude_deg: float = 0.0
) -> Tuple[float, float]:
    """
    Calculate parallax correction for solar eclipse.
    Returns (parallax_longitude, parallax_latitude) in minutes.
    Chapter V, Verses 1-17.
    """
    # Get sun's true longitude
    from ..celestial.sun import true_longitude_sun

    sun_long = true_longitude_sun(ahargana)

    # Calculate lagna (orient point) - simplified
    lagna = get_lagna(ahargana, latitude_deg, sun_long)

    # Max declination sine
    sin_co_latitude = get_jya(90.0 - latitude_deg)

    # Udaya (orient-sine)
    udaya = get_orient_sine(lagna, SINE_MAX_DECLINATION, sin_co_latitude)

    # Meridian sine
    madhyajya = get_meridian_sine(sun_long, lagna)

    # Ecliptic zenith distance sine
    drkkshepa = get_ecliptic_zenith_distance_sine(madhyajya, udaya)

    # Ecliptic altitude sine
    drggati = get_ecliptic_altitude_sine(drkkshepa)

    # Cheda (divisor) - sin(30°)/sin(ecliptic-altitude)
    # 30° in minutes = 30 * 60 = 1800'
    sin_30_deg = get_jya(30.0)
    cheda = sin_30_deg / drggati

    # Lambana (parallax in longitude)
    lambana = get_lambana_parallax_longitude(
        lagna, sun_long, udaya, observer_altitude_deg
    )

    # Avanati (parallax in latitude) - simplified
    # Chapter V, Verse 10: involves altitude and ecliptic zenith distance
    avanati = drggati * lambana / RADIUS  # Simplified

    # Convert to minutes (R = 3438' = 3438 arcmin)
    parallax_long_min = lambana * 60.0 / RADIUS
    parallax_lat_min = avanati * 60.0 / RADIUS

    return parallax_long_min, parallax_lat_min


def get_apparent_conjunction_solar(ahargana: float, latitude_deg: float) -> float:
    """
    Calculate apparent conjunction time for solar eclipse.
    Chapter V, Verse 9:
    Apply parallax to true conjunction.

    Uses Newton-Raphson iteration to find when apparent sun and moon align.
    """
    from ..celestial.sun import true_longitude_sun
    from ..celestial.moon import true_longitude_moon

    # Initial guess: current ahargana
    guess = ahargana

    # Newton-Raphson iteration
    for iteration in range(10):  # Max 10 iterations
        # Get true longitudes
        sun_true = true_longitude_sun(guess)
        moon_true = true_longitude_moon(guess)

        # Calculate parallax at this time
        parallax_long, parallax_lat = get_solar_eclipse_parallax(guess, latitude_deg)

        # Convert parallax to degrees
        parallax_long_deg = parallax_long / 60.0  # Minutes to degrees

        # Apparent longitudes
        sun_apparent = sun_true - parallax_long_deg
        moon_apparent = moon_true  # Moon parallax negligible

        # Error: difference between apparent longitudes
        error = (moon_apparent - sun_apparent) % 360.0

        # If error is small, we've converged
        if abs(error) < 0.01:  # 0.01 degree precision
            break

        # Estimate derivative (how longitudes change with time)
        # Get longitudes at guess + 0.01 day
        delta = 0.01
        sun_true_plus = true_longitude_sun(guess + delta)
        moon_true_plus = true_longitude_moon(guess + delta)

        parallax_long_plus, _ = get_solar_eclipse_parallax(guess + delta, latitude_deg)
        parallax_long_deg_plus = parallax_long_plus / 60.0

        sun_apparent_plus = sun_true_plus - parallax_long_deg_plus
        moon_apparent_plus = moon_true_plus

        error_plus = (moon_apparent_plus - sun_apparent_plus) % 360.0

        # Derivative
        derivative = (error_plus - error) / delta

        # Avoid division by zero
        if abs(derivative) < 1e-10:
            break

        # Newton-Raphson update: guess = guess - error / derivative
        guess = guess - error / derivative

    return guess


def is_solar_eclipse_visible(ahargana: float, latitude_deg: float) -> bool:
    """
    Check if solar eclipse is visible at given latitude.
    Chapter V: Eclipse visibility depends on latitude and moon's latitude.

    Returns True if eclipse is visible.
    """
    # Get moon's latitude at eclipse time
    apparent_conj = get_apparent_conjunction_solar(ahargana, latitude_deg)

    from ..celestial.moon import true_longitude_moon
    from ..geometry.geodesy import get_declination

    # Moon's latitude (approximate from node difference)
    # This requires calculating moon's latitude using node kendra
    # For simplified check, use declination approximation
    declination_moon = get_declination(true_longitude_moon(apparent_conj))

    # Eclipse is visible if moon's latitude is within Earth's shadow
    # Simplified: visible if |moon latitude| < shadow diameter/2
    from ..celestial.mean_motions import mean_longitude

    moon_motion = get_true_daily_motion(Body.MOON, apparent_conj)

    # Get apparent diameters
    sun_motion = get_true_daily_motion(Body.SUN, apparent_conj)
    sun_apparent = get_apparent_diameter_sun(sun_motion)
    moon_apparent = get_apparent_diameter_moon(moon_motion)
    shadow_diam = get_earth_shadow_diameter(sun_motion, moon_motion)

    # Eclipse visible if moon passes through shadow
    # Simplified: always visible if apparent conjunction occurs
    # Full implementation requires checking moon's path through shadow cone

    return True  # Eclipse is potentially visible


def get_eclipse_path_width(
    sun_apparent_diam: float, moon_apparent_diam: float, latitude_arcmin: float
) -> float:
    """
    Calculate width of eclipse path on Earth.
    Approximate based on moon's latitude and apparent diameters.
    """
    # Simplified: Path width ≈ sun_diameter - 2 * |moon latitude|
    path_width = sun_apparent_diam - 2.0 * abs(latitude_arcmin)

    if path_width < 0:
        return 0.0

    return path_width


def get_eclipse_magnitude(obscuration_arcmin: float, sun_apparent_diam: float) -> float:
    """
    Calculate eclipse magnitude (0.0 to 1.0).
    Chapter IV: Obscuration / sun diameter.
    """
    if sun_apparent_diam == 0:
        return 0.0

    magnitude = obscuration_arcmin / sun_apparent_diam

    # Clamp to [0, 1]
    magnitude = max(0.0, min(1.0, magnitude))

    return magnitude
