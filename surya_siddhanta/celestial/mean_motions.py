"""
Surya-Siddhanta Mean Motions
============================

Calculates mean longitudes of celestial bodies based on Ahargana (day count).
[Ch. I, v.29-36] Each body completes a specific number of revolutions per Mahayuga.
"""

from enum import Enum, auto
from dataclasses import dataclass
from ..core.constants import (
    REV_SUN,
    REV_MOON,
    REV_MARS,
    REV_MERCURY_SIGHRA,
    REV_JUPITER,
    REV_VENUS_SIGHRA,
    REV_SATURN,
    REV_MOON_APSIS,
    REV_MOON_NODE,
    DAYS_PER_MAHAYUGA,
)
from ..time.conversions import days_since_kali


class Body(Enum):
    """
    Enumeration of celestial bodies for mean motion calculations.

    For Mercury and Venus, we calculate Sighra (fast epicycle) positions
    since their mean positions are tied to the Sun.
    """

    SUN = auto()
    MOON = auto()
    MARS = auto()
    MERCURY = auto()  # Computes Sighra (Star) epicycle position
    JUPITER = auto()
    VENUS = auto()  # Computes Sighra (Star) epicycle position
    SATURN = auto()
    MOON_APSIS = auto()  # Moon's apogee
    MOON_NODE = auto()  # Moon's ascending node


# ============================================================================
# Revolution Mapping
# ============================================================================
# [Ch. I, v.29-36] Maps each body to its revolution count per Mahayuga

REVOLUTIONS = {
    Body.SUN: REV_SUN,
    Body.MOON: REV_MOON,
    Body.MARS: REV_MARS,
    Body.MERCURY: REV_MERCURY_SIGHRA,
    Body.JUPITER: REV_JUPITER,
    Body.VENUS: REV_VENUS_SIGHRA,
    Body.SATURN: REV_SATURN,
    Body.MOON_APSIS: REV_MOON_APSIS,
    Body.MOON_NODE: REV_MOON_NODE,
}


def get_mean_daily_motion(body: Body) -> float:
    """
    Calculate mean daily motion in degrees per day.

    [Ch. I] Formula: (Revolutions × 360°) / Days in Mahayuga
    This gives the average angular velocity of each celestial body.

    Args:
        body: The celestial body

    Returns:
        Daily motion in degrees (negative for retrograde bodies)
    """
    revs = REVOLUTIONS[body]
    # Degrees per day = (Revolutions × 360) / Days in Mahayuga
    motion = (revs * 360.0) / DAYS_PER_MAHAYUGA

    # [Ch. I, v.36] Moon's node moves retrograde (opposite direction)
    if body == Body.MOON_NODE:
        return -motion
    return motion


def mean_longitude(body: Body, ahargana: float) -> float:
    """
    Calculate mean longitude at a given Ahargana (days since Kali epoch).

    [Ch. I, v.29-36] The mean longitude is computed by multiplying the
    daily motion by the elapsed days since epoch.

    At the Kali Yuga epoch (Feb 18, 3102 BCE), the text assumes all mean
    longitudes start at 0° Aries as a computational convenience. This is
    based on Chapter I, verse 57, which states that at the end of the
    Krita age, the planets were at the initial point of Aries.

    Args:
        body: The celestial body
        ahargana: Days since Kali Yuga epoch

    Returns:
        Mean longitude in degrees [0, 360)
    """
    # [Ch. I] Formula: Mean Longitude = (Daily Motion × Ahargana) mod 360°
    # This is equivalent to: (Revolutions × Ahargana / Days in Mahayuga) × 360°

    daily_motion = get_mean_daily_motion(body)
    total_degrees = daily_motion * ahargana

    # [Ch. I, v.57] At Kali epoch, mean longitudes assumed to be 0° Aries
    # The text describes a great conjunction at the beginning of creation
    # For practical calculations, we treat the Kali epoch as having all
    # mean positions at 0°, though historically some traditions apply
    # bias corrections (bija) for observational accuracy

    # Note: Python float (double precision) provides sufficient accuracy
    # for typical historical periods spanning several millennia

    return total_degrees % 360.0
