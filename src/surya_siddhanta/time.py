"""
Surya-Siddhanta Time Keeping
============================

Implements time cycles, Ahargana (count of days), and epoch computations.
"""

from dataclasses import dataclass
from math import floor

# Epoch: Kali Yuga start
# Midnight at Ujjain, beginning of Friday, Feb 18, 3102 BCE (Julian)
# Julian Day Number for this epoch: 588,465.5
# However, Surya Siddhanta often calculates from "creation" or uses Mahayuga cycles.
# For practical purposes, we anchor to the Kali Yuga epoch.
KALI_EPOCH_JDN = 588465.5


def gregorian_to_jdn(year: int, month: int, day: int) -> float:
    """
    Convert Gregorian date to Julian Day Number.
    Algorithm from standard astronomical texts (Meeus/Duffett-Smith).
    """
    if month <= 2:
        year -= 1
        month += 12

    # Julian vs Gregorian check
    # Gregorian reform: Oct 1582.
    # We use Julian calendar for dates before 1582-10-15.

    is_gregorian = True
    if year < 1582:
        is_gregorian = False
    elif year == 1582:
        if month < 10:
            is_gregorian = False
        elif month == 10 and day < 15:
            is_gregorian = False

    if is_gregorian:
        A = floor(year / 100)
        B = 2 - A + floor(A / 4)
    else:
        B = 0

    jdn = (
        floor(365.25 * (year + 4716)) + floor(30.6001 * (month + 1)) + day + B - 1524.5
    )
    return jdn


def days_since_kali(jdn: float) -> float:
    """
    Calculate the number of days (Ahargana) elapsed since the Kali Yuga epoch.
    """
    return jdn - KALI_EPOCH_JDN
