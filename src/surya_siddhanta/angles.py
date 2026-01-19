"""
Surya-Siddhanta Angle Conversions
=================================

Implements angle conversion and manipulation functions.
[Ch. III] Direction, Place, and Time calculations use various angle representations.
"""

from typing import Tuple
from .sine_table import get_jya, get_kojya, inverse_jya, RADIUS
from .utils import normalize_angle


def deg_to_decimal(d: int, m: int, s: float) -> float:
    """
    Convert degrees, minutes, seconds to decimal degrees.

    [Throughout] The Surya Siddhanta frequently expresses angles in
    sexagesimal notation (degrees, minutes, seconds) where:
    - 1 degree = 60 arc-minutes
    - 1 arc-minute = 60 arc-seconds

    Args:
        d: Degrees (integer part)
        m: Arc-minutes (0-59)
        s: Arc-seconds (0.0-59.999)

    Returns:
        Decimal degrees (e.g., 77°17' = 77.283333°)
    """
    return d + (m / 60.0) + (s / 3600.0)


def decimal_to_dms(deg: float) -> Tuple[int, int, float]:
    """
    Convert decimal degrees to degrees, minutes, seconds.

    [Throughout] Converts modern decimal notation back to the
    traditional sexagesimal format used in the Surya Siddhanta.

    Args:
        deg: Decimal degrees (e.g., 77.283333)

    Returns:
        Tuple of (degrees, minutes, seconds) (e.g., 77°17'0")
    """
    d = int(deg)
    rem = (deg - d) * 60.0
    m = int(rem)
    s = (rem - m) * 60.0
    return d, m, s


def sign_longitude_to_deg(sign: int, deg: int, min: int = 0) -> float:
    """
    Convert zodiac sign notation to longitude in degrees.

    [Ch. XIV, v.16] The ecliptic is divided into 12 signs (Rasis),
    each spanning 30°. Positions are expressed as "sign, degree, minute":
    - Sign 0 (Aries): 0°-30°
    - Sign 1 (Taurus): 30°-60°
    - ...
    - Sign 11 (Pisces): 330°-360°

    Example: 2s 15° 30' = 2×30° + 15° + 30' = 75.5°

    Args:
        sign: Zodiac sign number (0-11)
        deg: Degrees within the sign (0-29)
        min: Arc-minutes within the degree (0-59)

    Returns:
        Absolute longitude in degrees [0, 360)
    """
    longitude = sign * 30.0 + deg + (min / 60.0)
    return longitude % 360.0


def deg_to_sign_longitude(longitude: float) -> Tuple[int, int, int]:
    """
    Convert longitude in degrees to zodiac sign notation.

    [Ch. XIV, v.16] Converts absolute longitude to the traditional
    sign-based notation used throughout the text.

    Example: 75.5° = 2s 15° 30' (Gemini 15° 30')

    Args:
        longitude: Absolute longitude in degrees

    Returns:
        Tuple of (sign, degrees, minutes)
    """
    sign = int(longitude / 30.0)
    rem = longitude % 30.0
    deg = int(rem)
    min_val = int((rem - deg) * 60.0)
    return sign, deg, min_val


def dms_to_arcmin(d: int, m: int, s: float = 0) -> float:
    """
    Convert degrees, minutes, seconds to arc-minutes.

    [Ch. IV-V] Eclipse calculations frequently use arc-minutes as the
    primary unit for angular measurements and diameters.

    Conversion: 1 degree = 60 arc-minutes, 1 arc-minute = 60 arc-seconds

    Args:
        d: Degrees
        m: Arc-minutes
        s: Arc-seconds (optional)

    Returns:
        Total arc-minutes
    """
    total = d * 60.0 + m + (s / 60.0)
    return total


def arcmin_to_dms(arcmin: float) -> Tuple[int, int, float]:
    """
    Convert arc-minutes to degrees, minutes, seconds.

    [Ch. IV-V] Inverse of dms_to_arcmin, used for displaying
    eclipse calculations in traditional format.

    Args:
        arcmin: Total arc-minutes

    Returns:
        Tuple of (degrees, minutes, seconds)
    """
    total_deg = arcmin / 60.0
    d = int(total_deg)
    rem = (total_deg - d) * 60.0
    m = int(rem)
    s = (rem - m) * 60.0
    return d, m, s


def get_quadrant(angle_deg: float) -> int:
    """
    Get the quadrant (1-4) for a given angle.

    [Ch. III] Quadrants are used in various calculations for applying
    correct signs to trigonometric functions and corrections.

    Quadrant mapping:
    - Quadrant 1: 0°-90° (Aries to Cancer)
    - Quadrant 2: 90°-180° (Cancer to Libra)
    - Quadrant 3: 180°-270° (Libra to Capricorn)
    - Quadrant 4: 270°-360° (Capricorn to Aries)

    Args:
        angle_deg: Angle in degrees

    Returns:
        Quadrant number (1-4)
    """
    norm_angle = angle_deg % 360.0
    quadrant = int(norm_angle / 90.0) + 1
    return quadrant


def supplement_angle(angle_deg: float) -> float:
    """
    Get the supplement of an angle (180° - angle).

    [Ch. II-III] Used in symmetry operations and trigonometric identities
    where sin(180° - θ) = sin(θ) and cos(180° - θ) = -cos(θ).

    Args:
        angle_deg: Angle in degrees

    Returns:
        Supplementary angle in degrees
    """
    return 180.0 - angle_deg


def complement_angle(angle_deg: float) -> float:
    """
    Get the complement of an angle (90° - angle).

    [Ch. III] Used in co-function identities where:
    - sin(90° - θ) = cos(θ) (basis for Kojya/co-sine)
    - cos(90° - θ) = sin(θ)

    Args:
        angle_deg: Angle in degrees

    Returns:
        Complementary angle in degrees
    """
    return 90.0 - angle_deg


def versine(angle_deg: float) -> float:
    """
    Calculate versed sine (versine) of an angle.

    [Ch. III] The versine (also called utkrama-jya in Sanskrit) is defined as:
    Versine(θ) = R × (1 - cos(θ)) = R - Kojya(θ)

    This function measures the "height" of the arc from the horizontal diameter
    and was useful in ancient astronomy for certain geometrical constructions.

    Args:
        angle_deg: Angle in degrees

    Returns:
        Versine value (scaled by R = 3438)
    """
    cos_val = get_kojya(angle_deg)
    return RADIUS - cos_val
