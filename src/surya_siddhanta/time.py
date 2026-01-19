"""
Surya-Siddhanta Time Keeping
============================

Implements time cycles, Ahargana (count of days), and epoch computations.
"""

from dataclasses import dataclass
from math import floor

# ============================================================================
# Epoch Definition
# ============================================================================

# [Ch. I, v.57] Kali Yuga epoch (starting point for all calculations)
# Midnight at Ujjain, beginning of Friday, Feb 18, 3102 BCE (Julian calendar)
# Julian Day Number: 588,465.5
# The Surya Siddhanta calculates from the beginning of creation (Kalpa),
# but for practical purposes we anchor to the Kali Yuga epoch
KALI_EPOCH_JDN = 588465.5


def gregorian_to_jdn(year: int, month: int, day: int) -> float:
    """
    Convert Gregorian/Julian date to Julian Day Number (JDN).

    Uses standard astronomical algorithm (Meeus/Duffett-Smith).
    Automatically handles Julian calendar for dates before Oct 15, 1582.

    Args:
        year: Year (negative for BCE)
        month: Month (1-12)
        day: Day of month (1-31)

    Returns:
        Julian Day Number (JDN) at noon UT
    """
    if month <= 2:
        year -= 1
        month += 12

    # Determine calendar system: Julian vs Gregorian
    # Gregorian reform occurred on October 15, 1582
    # Use Julian calendar for all dates before this
    is_gregorian = True
    if year < 1582:
        is_gregorian = False
    elif year == 1582:
        if month < 10:
            is_gregorian = False
        elif month == 10 and day < 15:
            is_gregorian = False

    # Apply Gregorian correction for leap year calculation
    if is_gregorian:
        A = floor(year / 100)
        B = 2 - A + floor(A / 4)  # Corrects for century leap years
    else:
        B = 0

    # Calculate Julian Day Number
    jdn = (
        floor(365.25 * (year + 4716)) + floor(30.6001 * (month + 1)) + day + B - 1524.5
    )
    return jdn


def days_since_kali(jdn: float) -> float:
    """
    Calculate Ahargana (count of civil days since Kali Yuga epoch).

    [Ch. I, v.57-59] Ahargana is the fundamental measure of time elapsed
    from the Kali Yuga epoch (Feb 18, 3102 BCE). All astronomical positions
    are calculated based on this day count.

    Args:
        jdn: Julian Day Number

    Returns:
        Number of days since Kali Yuga epoch (can be negative for dates before epoch)
    """
    return jdn - KALI_EPOCH_JDN
