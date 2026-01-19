"""
Surya-Siddhanta Utilities
=========================

Helper functions for angle normalization and conversion.
"""

from typing import Tuple


def normalize_angle(angle_deg: float) -> float:
    """
    Normalize angle to [0, 360) range.
    """
    return angle_deg % 360.0


def deg_to_dms(deg: float) -> Tuple[int, int, float]:
    """
    Convert decimal degrees to Degrees, Minutes, Seconds.
    """
    d = int(deg)
    rem = (deg - d) * 60.0
    m = int(rem)
    s = (rem - m) * 60.0
    return d, m, s


def dms_to_deg(d: int, m: int, s: float) -> float:
    """
    Convert Degrees, Minutes, Seconds to decimal degrees.
    """
    return d + (m / 60.0) + (s / 3600.0)
