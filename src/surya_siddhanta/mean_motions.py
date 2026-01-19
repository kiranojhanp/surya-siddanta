"""
Surya-Siddhanta Mean Motions
============================

Calculates mean longitudes of planets based on Ahargana.
"""

from enum import Enum, auto
from dataclasses import dataclass
from .constants import (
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
from .time import days_since_kali


class Body(Enum):
    SUN = auto()
    MOON = auto()
    MARS = auto()
    MERCURY = auto()  # Computes Sighra (Star)
    JUPITER = auto()
    VENUS = auto()  # Computes Sighra (Star)
    SATURN = auto()
    MOON_APSIS = auto()
    MOON_NODE = auto()


# Revolutions map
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
    Get mean daily motion in degrees.
    """
    revs = REVOLUTIONS[body]
    # Degrees per day = (Revolutions * 360) / Days in Mahayuga
    motion = (revs * 360.0) / DAYS_PER_MAHAYUGA

    # Retrograde check for nodes (Moon's node moves backwards)
    if body == Body.MOON_NODE:
        return -motion
    return motion


def mean_longitude(body: Body, ahargana: float) -> float:
    """
    Calculate mean longitude at a given Ahargana (days since epoch).

    Args:
        body: The celestial body.
        ahargana: Days since Kali Yuga epoch.

    Returns:
        Longitude in degrees [0, 360).
    """
    # Formula: (Revolutions * Ahargana / Days in Mahayuga) * 360
    # Implemented as (Daily Motion * Ahargana)
    # We use high precision float, but for extreme epochs, we might need fractional arithmetic.
    # Python floats are double precision, usually sufficient for typical historical periods.

    daily_motion = get_mean_daily_motion(body)
    total_degrees = daily_motion * ahargana

    # Add epoch longitude offset if necessary (Chapter I says at end of Krita Yuga,
    # mean places were 0. Kali Yuga start is distinct, but often treated as 0 for mean planets
    # in simplified models. However, exact SS calculation requires knowing the offset).
    #
    # The text (I, 57) says at the end of the Krita age, the planets were at the initial point of Aries.
    # The Kali Yuga started 2,163,102 years *after* creation? Or is it measured from a conjunction?
    # Standard usage: At Kali epoch (midnight Ujjain), mean longitudes are assumed 0 for:
    # Sun, Moon, Mars, Mercury (Sighra), Jupiter, Venus (Sighra), Saturn.
    #
    # However, biases (bija) exist. The prompt asks for "faithful" implementation.
    # Original SS implies conjunction at 0 Aries at the beginning of the Yuga.
    # We will assume 0.0 offset for now as per the "mean planets at zero" convention for the epoch.

    # Corrections:
    # Moon's Apogee and Node might not be exactly 0 at Kali start in all interpretations,
    # but strictly following the Mahayuga integer revolutions implies they hit 0 at the Yuga boundaries.

    return total_degrees % 360.0
