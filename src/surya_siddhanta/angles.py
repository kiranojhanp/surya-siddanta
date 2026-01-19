"""
Surya-Siddhanta Angle Conversions
===============================

Implements angle conversion and manipulation functions.
Chapter III: Direction, Place, and Time calculations.
"""

from typing import Tuple
from .sine_table import get_jya, get_kojya, inverse_jya, RADIUS
from .utils import normalize_angle


def deg_to_decimal(d: int, m: int, s: float) -> float:
    """
    Convert degrees, minutes, seconds to decimal degrees.
    Used throughout Surya-Siddhanta calculations.
    """
    return d + (m / 60.0) + (s / 3600.0)


def decimal_to_dms(deg: float) -> Tuple[int, int, float]:
    """
    Convert decimal degrees to degrees, minutes, seconds.
    """
    d = int(deg)
    rem = (deg - d) * 60.0
    m = int(rem)
    s = (rem - m) * 60.0
    return d, m, s


def sign_longitude_to_deg(sign: int, deg: int, min: int = 0) -> float:
    """
    Convert sign (0-11), degree, minute to longitude in degrees.
    """
    longitude = sign * 30.0 + deg + (min / 60.0)
    return longitude % 360.0


def deg_to_sign_longitude(longitude: float) -> Tuple[int, int, int]:
    """
    Convert longitude in degrees to (sign, degree, minute).
    """
    sign = int(longitude / 30.0)
    rem = longitude % 30.0
    deg = int(rem)
    min_val = int((rem - deg) * 60.0)
    return sign, deg, min_val


def dms_to_arcmin(d: int, m: int, s: float = 0) -> float:
    """
    Convert degrees, minutes, seconds to arcminutes.
    1 degree = 60 arcminutes.
    """
    total = d * 60.0 + m + (s / 60.0)
    return total


def arcmin_to_dms(arcmin: float) -> Tuple[int, int, float]:
    """
    Convert arcminutes to degrees, minutes, seconds.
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
    Chapter III: Used in various calculations for signs.
    0-90: Quadrant 1
    90-180: Quadrant 2
    180-270: Quadrant 3
    270-360: Quadrant 4
    """
    norm_angle = angle_deg % 360.0
    quadrant = int(norm_angle / 90.0) + 1
    return quadrant


def supplement_angle(angle_deg: float) -> float:
    """
    Get the supplement of an angle (180 - angle).
    Used in many Surya-Siddhanta formulas.
    """
    return 180.0 - angle_deg


def complement_angle(angle_deg: float) -> float:
    """
    Get the complement of an angle (90 - angle).
    Used in Chapter III calculations.
    """
    return 90.0 - angle_deg


def versine(angle_deg: float) -> float:
    """
    Calculate versed sine (versine) of an angle.
    Versine = 1 - cos(angle) or R(1 - cos) = R - R cos(angle)
    Chapter III: Used in some conversions.
    """
    cos_val = get_kojya(angle_deg)
    return RADIUS - cos_val
