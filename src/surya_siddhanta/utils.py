"""
Surya-Siddhanta Utilities
=========================

Helper functions for angle normalization and conversion.
[Throughout] These utility functions support calculations across all chapters.
"""

from typing import Tuple


def normalize_angle(angle_deg: float) -> float:
    """
    Normalize angle to [0, 360) range.

    [Throughout] All angular calculations in the Surya Siddhanta operate
    within the 360° circle. This function ensures that any angle (positive,
    negative, or exceeding 360°) is brought into the standard range.

    Examples:
    - 370° → 10°
    - -30° → 330°
    - 720° → 0°

    This is essential for:
    - Computing differences between celestial longitudes
    - Determining quadrants and signs
    - Applying corrections that may result in values outside [0, 360)

    Args:
        angle_deg: Angle in degrees (any value)

    Returns:
        Normalized angle in degrees [0, 360)
    """
    return angle_deg % 360.0


def deg_to_dms(deg: float) -> Tuple[int, int, float]:
    """
    Convert decimal degrees to Degrees, Minutes, Seconds.

    [Throughout] The Surya Siddhanta expresses all angles in sexagesimal
    notation (base-60 system): degrees, arc-minutes, arc-seconds.
    This function converts modern decimal degrees to the traditional format.

    Format:
    - 1 degree = 60 arc-minutes
    - 1 arc-minute = 60 arc-seconds

    Example: 77.283333° → 77° 17' 0"

    Args:
        deg: Decimal degrees

    Returns:
        Tuple of (degrees, arc-minutes, arc-seconds)
    """
    d = int(deg)
    rem = (deg - d) * 60.0
    m = int(rem)
    s = (rem - m) * 60.0
    return d, m, s


def dms_to_deg(d: int, m: int, s: float) -> float:
    """
    Convert Degrees, Minutes, Seconds to decimal degrees.

    [Throughout] This converts the traditional sexagesimal notation used
    throughout the Surya Siddhanta into modern decimal degrees for computation.

    Example: 77° 17' 0" → 77.283333°

    Args:
        d: Degrees (integer)
        m: Arc-minutes (0-59)
        s: Arc-seconds (0.0-59.999)

    Returns:
        Decimal degrees
    """
    return d + (m / 60.0) + (s / 3600.0)
