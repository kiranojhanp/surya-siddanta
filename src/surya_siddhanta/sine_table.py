"""
Surya-Siddhanta Trigonometry (Sine Table)
=========================================

Implements the 24 sine values (Jya) and interpolation logic.
[Ch. II, v.15-22] The text provides a 24-point sine table for astronomical calculations.
"""

import math
from typing import List

# ============================================================================
# Trigonometric Constants
# ============================================================================

# [Ch. II, v.15-16] Radius of the great circle
# R = 3438 corresponds to a circle where 1 arc-minute = 1 unit of length
# This makes the full circumference = 360° × 60' = 21,600 units
RADIUS = 3438.0

# [Ch. II, v.15] Arc increment between table entries
# Each entry represents sine at intervals of 3° 45' (225 arc-minutes)
ARC_INCREMENT_MIN = 225.0

# ============================================================================
# The 24 Sine Values (Jya-pindas)
# ============================================================================
# [Ch. II, v.17-22] The base sine values for every 3°45' (225') of arc
# These values represent R × sin(θ) where R = 3438
#
# Table structure:
# Entry 1:  sin(3°45')  = 225
# Entry 2:  sin(7°30')  = 449
# ...
# Entry 24: sin(90°)    = 3438 (= R)

SINE_TABLE = [
    225,  # [v.17] sin(3°45')
    449,  # [v.17] sin(7°30')
    671,  # [v.17] sin(11°15')
    890,  # [v.18] sin(15°)
    1105,  # [v.18] sin(18°45')
    1315,  # [v.18] sin(22°30')
    1520,  # [v.19] sin(26°15')
    1719,  # [v.19] sin(30°)
    1910,  # [v.19] sin(33°45')
    2093,  # [v.20] sin(37°30')
    2267,  # [v.20] sin(41°15')
    2431,  # [v.20] sin(45°)
    2585,  # [v.21] sin(48°45')
    2728,  # [v.21] sin(52°30')
    2859,  # [v.21] sin(56°15')
    2978,  # [v.22] sin(60°)
    3084,  # [v.22] sin(63°45')
    3177,  # [v.22] sin(67°30')
    3256,  # [v.22] sin(71°15')
    3321,  # [v.22] sin(75°)
    3372,  # [v.22] sin(78°45')
    3409,  # [v.22] sin(82°30')
    3431,  # [v.22] sin(86°15')
    3438,  # [v.22] sin(90°) = R
]


def get_jya(angle_deg: float) -> float:
    """
    Calculate the Indian Sine (Jya) for a given angle in degrees.

    [Ch. II, v.15-22] Uses linear interpolation on the 24-point sine table.
    The Jya value represents R × sin(θ) where R = 3438.

    The function handles all four quadrants using symmetry:
    - Quadrant 1 (0°-90°): Direct lookup
    - Quadrant 2 (90°-180°): Mirror of quadrant 1
    - Quadrants 3-4 (180°-360°): Negative values

    Args:
        angle_deg: Angle in degrees (any value, will be normalized to 0-360)

    Returns:
        The Jya value (R × sin(θ)), signed for quadrants 3 and 4
    """
    # Normalize angle to 0-360 range
    angle_deg = angle_deg % 360.0

    # Determine quadrant and calculate remainder
    quadrant = int(angle_deg / 90.0)
    remainder_deg = angle_deg % 90.0

    # Apply quadrant symmetry to reduce to first quadrant (0-90°)
    # Sine function has specific symmetry properties in each quadrant
    if quadrant == 0:
        # First quadrant: use angle as-is
        eff_angle = remainder_deg
    elif quadrant == 1:
        # Second quadrant: sin(90° + x) = sin(90° - x)
        eff_angle = 90.0 - remainder_deg
    elif quadrant == 2:
        # Third quadrant: sin(180° + x) = -sin(x)
        eff_angle = remainder_deg
    else:  # quadrant == 3
        # Fourth quadrant: sin(270° + x) = -sin(90° - x)
        eff_angle = 90.0 - remainder_deg

    # Sine is negative in quadrants 3 and 4 (180°-360°)
    sign = 1.0
    if quadrant >= 2:
        sign = -1.0

    # Convert angle from degrees to arc-minutes
    angle_min = eff_angle * 60.0

    # Find position in sine table
    index_float = angle_min / ARC_INCREMENT_MIN
    index = int(index_float)

    # Handle edge case: angle is exactly 90°
    if index >= 24:
        return sign * SINE_TABLE[23]  # Returns 3438 (= R)

    # [Ch. II] Linear interpolation between table values
    # Formula: Jya(θ) = Jya(n) + (residual / 225') × [Jya(n+1) - Jya(n)]
    # where n is the table index and residual is the fractional part

    val_base = 0.0 if index == 0 else SINE_TABLE[index - 1]
    val_next = SINE_TABLE[index] if index < 24 else SINE_TABLE[23]

    # Calculate fractional part for interpolation
    fraction = index_float - index
    interpolated_val = val_base + fraction * (val_next - val_base)

    return sign * interpolated_val


def get_kojya(angle_deg: float) -> float:
    """
    Calculate the Indian Cosine (Kojya) for a given angle.

    [Ch. II] Kojya is defined using the complementary angle:
    Kojya(θ) = Jya(90° - θ) = R × cos(θ)

    This uses the trigonometric identity: cos(θ) = sin(90° - θ)

    Args:
        angle_deg: Angle in degrees

    Returns:
        The Kojya value (R × cos(θ))
    """
    return get_jya(90.0 - angle_deg)


def inverse_jya(jya_val: float) -> float:
    """
    Calculate the arc (angle) in degrees for a given Jya value.

    This is the inverse of get_jya, computing θ from Jya(θ).
    The text doesn't explicitly specify an inverse table lookup method,
    so we use the modern arcsine function for accuracy.

    Args:
        jya_val: The Jya value (R × sin(θ))

    Returns:
        Angle in degrees (0° to 90° range for positive input)
    """
    # Convert Jya value back to ratio: sin(θ) = Jya / R
    ratio = jya_val / RADIUS

    # Clamp ratio to valid range [-1, 1] for safety
    ratio = max(-1.0, min(1.0, ratio))

    # Calculate angle using inverse sine: θ = arcsin(Jya / R)
    return math.degrees(math.asin(ratio))
