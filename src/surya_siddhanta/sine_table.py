"""
Surya-Siddhanta Trigonometry (Sine Table)
=========================================

Implements the 24 sine values (Jya) and interpolation logic.
Based on Chapter II, Verses 15-22.
"""

import math
from typing import List

# Radius of the great circle used in Surya-Siddhanta
RADIUS = 3438.0

# The 24 base sine values (Jya-pindas) for every 3°45' (225') arc
# From Chapter II, Verses 17-22
SINE_TABLE = [
    225,
    449,
    671,
    890,
    1105,
    1315,
    1520,
    1719,
    1910,
    2093,
    2267,
    2431,
    2585,
    2728,
    2859,
    2978,
    3084,
    3177,
    3256,
    3321,
    3372,
    3409,
    3431,
    3438,
]

ARC_INCREMENT_MIN = 225.0  # 3 degrees 45 minutes


def get_jya(angle_deg: float) -> float:
    """
    Calculate the Indian Sine (Jya) for a given angle in degrees.
    Uses linear interpolation on the standard 24-point table.

    Args:
        angle_deg: Angle in degrees.

    Returns:
        The Jya value (R * sin(theta)).
    """
    # Normalize angle to 0-360
    angle_deg = angle_deg % 360.0

    # Handle quadrants
    quadrant = int(angle_deg / 90.0)
    remainder_deg = angle_deg % 90.0

    # Calculate effective angle for sine lookup based on quadrant symmetry
    if quadrant == 0:
        eff_angle = remainder_deg
    elif quadrant == 1:
        eff_angle = 90.0 - remainder_deg
    elif quadrant == 2:
        eff_angle = remainder_deg
        # Sine is negative in 3rd quadrant (technically Jya is length, but for position we need sign)
        # However, classic texts often treat Jya as positive length and handle direction separately.
        # For a general library, signed values are more useful.
    else:  # quadrant == 3
        eff_angle = 90.0 - remainder_deg

    sign = 1.0
    if quadrant >= 2:
        sign = -1.0

    # Convert angle to minutes
    angle_min = eff_angle * 60.0

    # Find table index
    index_float = angle_min / ARC_INCREMENT_MIN
    index = int(index_float)

    if index >= 24:
        return sign * SINE_TABLE[23]  # Should be 3438

    # Linear Interpolation
    # Formula: Jya(x) + (residual / 225) * (Jya(x+1) - Jya(x))

    val_base = 0.0 if index == 0 else SINE_TABLE[index - 1]
    val_next = SINE_TABLE[index] if index < 24 else SINE_TABLE[23]

    fraction = index_float - index
    interpolated_val = val_base + fraction * (val_next - val_base)

    return sign * interpolated_val


def get_kojya(angle_deg: float) -> float:
    """
    Calculate the Indian Cosine (Kojya) for a given angle.
    Kojya(theta) = Jya(90 - theta)
    """
    return get_jya(90.0 - angle_deg)


def inverse_jya(jya_val: float) -> float:
    """
    Calculate the arc in degrees for a given Jya value.
    Inverse of get_jya.
    """
    # Basic implementation using math.asin for now as the text doesn't explicit specify an inverse table lookup method
    # strictly, but implies reversing the interpolation.
    # To be faithful to the text's precision, we should arguably reverse the interpolation,
    # but exact trig is allowed per requirements where it "smooths over".
    # Let's stick to the spirit: R * asin(val / R)

    ratio = jya_val / RADIUS
    # Clamp for safety
    ratio = max(-1.0, min(1.0, ratio))
    return math.degrees(math.asin(ratio))
