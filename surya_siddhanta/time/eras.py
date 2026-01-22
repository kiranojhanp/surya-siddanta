"""
Surya-Siddhanta Era Systems
============================

Implements conversions between major Indian calendar eras.

The traditional Indian calendar uses various eras (counting systems) for year numbering.
This module provides conversions between the major eras used in Hindu calendars:

1. Kali Yuga Era (3102 BCE epoch) - Used in Surya Siddhanta
2. Vikram Samvat (57 BCE epoch) - Popular in North India
3. Shalivahana Shaka (78 CE epoch) - Popular in South India, basis for Indian National Calendar

Reference: "The Calendars of India" by Vinod K. Mishra, Chapter 6
"""

from typing import Tuple

from .conversions import KALI_EPOCH_JDN, gregorian_to_jdn, days_since_kali


# ============================================================================
# Era Epoch Definitions
# ============================================================================

# Kali Yuga epoch: Friday, February 18, 3102 BCE (Julian calendar)
# This is the base epoch used throughout Surya Siddhanta calculations
KALI_YUGA_EPOCH_YEAR = -3101  # 3102 BCE in astronomical year numbering (year 0 = 1 BCE)

# Vikram Samvat epoch: 57 BCE
# Most widely used era in North India, named after King Vikramaditya
# Difference from Kali Yuga: 3102 - 57 = 3045 years
VIKRAM_SAMVAT_OFFSET = 3045

# Shalivahana Shaka epoch: 78 CE (March 22, 78 CE in proleptic Gregorian)
# Used in South India and forms the basis of the Indian National Calendar
# Kali year 3179 corresponds to Shaka year 0
SHALIVAHANA_SHAKA_OFFSET = 3179

# Nepal Sambat epoch: 879 CE (October/November 879 CE)
# National calendar of Nepal, used alongside Vikram Samvat
# Kali year 3980 corresponds to Nepal Sambat year 0
NEPAL_SAMBAT_OFFSET = 3980


# ============================================================================
# Era Year Conversions
# ============================================================================


def kali_year_from_ahargana(ahargana: float) -> int:
    """
    Calculate Kali Yuga year from Ahargana (day count).

    [Ch. I, v.57] The Kali Yuga year increments at the beginning of Chaitra
    (around March-April when Sun enters Aries at 0° longitude).

    Args:
        ahargana: Days since Kali Yuga epoch (Feb 18, 3102 BCE)

    Returns:
        Kali Yuga year (1 = year starting 3102 BCE, increases forward in time)

    Example:
        >>> ahargana = 0.0  # Kali Yuga epoch day
        >>> kali_year_from_ahargana(ahargana)
        1
    """
    from .conversions import jdn_to_gregorian, KALI_EPOCH_JDN

    jd = KALI_EPOCH_JDN + ahargana
    g_year, g_month, g_day = jdn_to_gregorian(jd)

    kali_year = g_year + 3101

    # The Hindu new year (Chaitra month) starts around March 21-22.
    # If the Gregorian date is before the Hindu new year, we're in the previous Hindu year.
    if g_month < 3 or (g_month == 3 and g_day < 21):
        return kali_year
    else:
        # After the new year, a new Kali year has begun.
        return kali_year + 1


def kali_to_vikram_samvat(kali_year: int) -> int:
    """
    Convert Kali Yuga year to Vikram Samvat year.

    Vikram Samvat is traditionally believed to have been started by King Vikramaditya
    in 57 BCE. It is widely used in North India, Nepal, and by Hindu communities.

    Formula: Vikram Samvat = Kali Year - 3045

    Args:
        kali_year: Year in Kali Yuga era (1 = 3102 BCE)

    Returns:
        Year in Vikram Samvat era (1 = 57 BCE)

    Example:
        >>> kali_to_vikram_samvat(3045)
        0
        >>> kali_to_vikram_samvat(3046)
        1
    """
    return kali_year - VIKRAM_SAMVAT_OFFSET


def kali_to_shalivahana_shaka(kali_year: int) -> int:
    """
    Convert Kali Yuga year to Shalivahana Shaka year.

    The Shaka era was established by the Satavahana king Shalivahana in 78 CE.
    This era is used in South India and forms the basis of the Indian National Calendar
    (adopted in 1957).

    Formula: Shalivahana Shaka = Kali Year - 3179

    Args:
        kali_year: Year in Kali Yuga era (1 = 3102 BCE)

    Returns:
        Year in Shalivahana Shaka era (1 = 78 CE)

    Example:
        >>> kali_to_shalivahana_shaka(3179)
        0
        >>> kali_to_shalivahana_shaka(3180)
        1
    """
    return kali_year - SHALIVAHANA_SHAKA_OFFSET


def vikram_samvat_to_kali(vikram_year: int) -> int:
    """
    Convert Vikram Samvat year to Kali Yuga year.

    Args:
        vikram_year: Year in Vikram Samvat era

    Returns:
        Year in Kali Yuga era
    """
    return vikram_year + VIKRAM_SAMVAT_OFFSET


def shalivahana_shaka_to_kali(shaka_year: int) -> int:
    """
    Convert Shalivahana Shaka year to Kali Yuga year.

    Args:
        shaka_year: Year in Shalivahana Shaka era

    Returns:
        Year in Kali Yuga era
    """
    return shaka_year + SHALIVAHANA_SHAKA_OFFSET


def kali_to_nepal_sambat(kali_year: int) -> int:
    """
    Convert Kali Yuga year to Nepal Sambat year.

    Nepal Sambat was introduced in 879 CE by a merchant named Sankhadhar Sakhwa
    to commemorate paying off all debts of the Nepalese people. It is the
    official national calendar of Nepal.

    Formula: Nepal Sambat = Kali Year - 3980

    Args:
        kali_year: Year in Kali Yuga era (1 = 3102 BCE)

    Returns:
        Year in Nepal Sambat era (1 = 879 CE)

    Example:
        >>> kali_to_nepal_sambat(3980)
        0
        >>> kali_to_nepal_sambat(3981)
        1
    """
    return kali_year - NEPAL_SAMBAT_OFFSET


def nepal_sambat_to_kali(nepal_sambat_year: int) -> int:
    """
    Convert Nepal Sambat year to Kali Yuga year.

    Args:
        nepal_sambat_year: Year in Nepal Sambat era

    Returns:
        Year in Kali Yuga era
    """
    return nepal_sambat_year + NEPAL_SAMBAT_OFFSET


def gregorian_year_to_kali_approximate(gregorian_year: int) -> int:
    """
    Approximate conversion from Gregorian year to Kali Yuga year.

    This is an approximation because the Kali year increments at the vernal equinox
    (around March 21), while Gregorian year increments on January 1.

    For dates between January 1 and March 21, the Kali year is one less than calculated.
    For accurate conversion, use kali_year_from_ahargana() with full date.

    Formula: Kali Year ≈ Gregorian Year + 3102

    Args:
        gregorian_year: Year in Gregorian calendar (CE/AD, negative for BCE)

    Returns:
        Approximate Kali Yuga year

    Example:
        >>> gregorian_year_to_kali_approximate(2024)
        5126
        >>> gregorian_year_to_kali_approximate(-3102)  # 3102 BCE
        0
    """
    return gregorian_year + 3102


def gregorian_year_to_vikram_samvat_approximate(gregorian_year: int) -> int:
    """
    Approximate conversion from Gregorian year to Vikram Samvat year.

    Note: Vikram Samvat year typically increments in mid-March to mid-April.
    For dates before the new year, subtract 1 from the result.

    Formula: Vikram Samvat ≈ Gregorian Year + 57

    Args:
        gregorian_year: Year in Gregorian calendar (CE/AD)

    Returns:
        Approximate Vikram Samvat year

    Example:
        >>> gregorian_year_to_vikram_samvat_approximate(2024)
        2081
    """
    return gregorian_year + 57


def gregorian_year_to_shalivahana_shaka_approximate(gregorian_year: int) -> int:
    """
    Approximate conversion from Gregorian year to Shalivahana Shaka year.

    Note: Shaka year increments on March 22 (or March 21 in leap years).
    For dates between January 1 and March 21/22, subtract 1 from the result.

    Formula: Shalivahana Shaka ≈ Gregorian Year - 78

    Args:
        gregorian_year: Year in Gregorian calendar (CE/AD)

    Returns:
        Approximate Shalivahana Shaka year

    Example:
        >>> gregorian_year_to_shalivahana_shaka_approximate(2024)
        1946
    """
    return gregorian_year - 78


def gregorian_year_to_nepal_sambat_approximate(gregorian_year: int) -> int:
    """
    Approximate conversion from Gregorian year to Nepal Sambat year.

    Note: Nepal Sambat year increments around late October to mid-November
    (during the month of Kartik). For dates before the new year, subtract 1.

    Formula: Nepal Sambat ≈ Gregorian Year - 879

    Args:
        gregorian_year: Year in Gregorian calendar (CE/AD)

    Returns:
        Approximate Nepal Sambat year

    Example:
        >>> gregorian_year_to_nepal_sambat_approximate(2024)
        1145
    """
    return gregorian_year - 879


# ============================================================================
# Unified Era Conversion Function
# ============================================================================


def get_era_year(ahargana: float, era: str = "kali") -> int:
    """
    Get the year in a specified Indian calendar era.

    This function provides a unified interface for getting the year in any
    supported Indian calendar era based on the Ahargana (day count).

    Args:
        ahargana: Days since Kali Yuga epoch
        era: Era system - "kali", "vikram_samvat", "shalivahana_shaka", or "nepal_sambat"

    Returns:
        Year in the specified era

    Raises:
        ValueError: If era is not recognized

    Example:
        >>> ahargana = 1867178.0  # Around 2024 CE
        >>> get_era_year(ahargana, "kali")
        5126
        >>> get_era_year(ahargana, "vikram_samvat")
        2081
        >>> get_era_year(ahargana, "shalivahana_shaka")
        1947
        >>> get_era_year(ahargana, "nepal_sambat")
        1145
    """
    kali_year = kali_year_from_ahargana(ahargana)

    era_lower = era.lower().replace(" ", "_")

    if era_lower == "kali" or era_lower == "kali_yuga":
        return kali_year
    elif era_lower == "vikram_samvat" or era_lower == "vikram":
        return kali_to_vikram_samvat(kali_year)
    elif era_lower == "shalivahana_shaka" or era_lower == "shaka":
        return kali_to_shalivahana_shaka(kali_year)
    elif era_lower == "nepal_sambat" or era_lower == "nepal":
        return kali_to_nepal_sambat(kali_year)
    else:
        raise ValueError(
            f"Unknown era: {era}. Supported eras: 'kali', 'vikram_samvat', 'shalivahana_shaka', 'nepal_sambat'"
        )


def format_date_in_era(ahargana: float, era: str = "kali") -> str:
    """
    Format a date with its era year designation.

    Returns a human-readable string showing the year in the specified era.

    Args:
        ahargana: Days since Kali Yuga epoch
        era: Era system - "kali", "vikram_samvat", "shalivahana_shaka", or "nepal_sambat"

    Returns:
        Formatted string with era year and name

    Example:
        >>> ahargana = 1867178.0
        >>> format_date_in_era(ahargana, "vikram_samvat")
        'Vikram Samvat 2081'
        >>> format_date_in_era(ahargana, "nepal_sambat")
        'Nepal Sambat 1145'
    """
    year = get_era_year(ahargana, era)

    era_lower = era.lower().replace(" ", "_")

    if era_lower == "kali" or era_lower == "kali_yuga":
        return f"Kali Yuga {year}"
    elif era_lower == "vikram_samvat" or era_lower == "vikram":
        return f"Vikram Samvat {year}"
    elif era_lower == "shalivahana_shaka" or era_lower == "shaka":
        return f"Shalivahana Shaka {year}"
    elif era_lower == "nepal_sambat" or era_lower == "nepal":
        return f"Nepal Sambat {year}"
    else:
        raise ValueError(f"Unknown era: {era}")


def get_all_era_years(ahargana: float) -> dict:
    """
    Get the year in all supported Indian calendar eras.

    Returns a dictionary with year values for all major eras:
    Kali Yuga, Vikram Samvat, Shalivahana Shaka, and Nepal Sambat.

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Dictionary mapping era names to year values

    Example:
        >>> ahargana = 1867178.0
        >>> get_all_era_years(ahargana)
        {'kali_yuga': 5126, 'vikram_samvat': 2081, 'shalivahana_shaka': 1947, 'nepal_sambat': 1145}
    """
    kali_year = kali_year_from_ahargana(ahargana)

    return {
        "kali_yuga": kali_year,
        "vikram_samvat": kali_to_vikram_samvat(kali_year),
        "shalivahana_shaka": kali_to_shalivahana_shaka(kali_year),
        "nepal_sambat": kali_to_nepal_sambat(kali_year),
    }


# ============================================================================
# Era Information and Metadata
# ============================================================================


def get_era_info(era: str) -> dict:
    """
    Get detailed information about a specific era.

    Returns metadata including epoch date, regional usage, and historical context.

    Args:
        era: Era system - "kali", "vikram_samvat", "shalivahana_shaka", or "nepal_sambat"

    Returns:
        Dictionary with era information

    Raises:
        ValueError: If era is not recognized
    """
    era_lower = era.lower().replace(" ", "_")

    era_data = {
        "kali": {
            "name": "Kali Yuga",
            "epoch_date": "February 18, 3102 BCE",
            "epoch_year_gregorian": -3101,
            "region": "Pan-Indian (astronomical/scriptural)",
            "description": "Traditional astronomical era used in Surya Siddhanta and other ancient texts. Marks the beginning of the current Yuga (cosmic age) in Hindu cosmology.",
            "usage": "Primary era for astronomical calculations in traditional Indian astronomy.",
        },
        "vikram_samvat": {
            "name": "Vikram Samvat",
            "epoch_date": "57 BCE",
            "epoch_year_gregorian": -56,
            "region": "North India, Nepal",
            "description": "Named after King Vikramaditya. One of the most widely used eras in Hindu calendars, particularly in North India.",
            "usage": "Popular in North Indian Hindu calendars, official calendar of Nepal.",
        },
        "shalivahana_shaka": {
            "name": "Shalivahana Shaka",
            "epoch_date": "March 22, 78 CE",
            "epoch_year_gregorian": 78,
            "region": "South India",
            "description": "Named after King Shalivahana of the Satavahana dynasty. Forms the basis of the Indian National Calendar adopted in 1957.",
            "usage": "Used in South India, official era of the Indian National Calendar.",
        },
        "nepal_sambat": {
            "name": "Nepal Sambat",
            "epoch_date": "October/November 879 CE",
            "epoch_year_gregorian": 879,
            "region": "Nepal",
            "description": "National calendar of Nepal, established by a merchant named Sankhadhar Sakhwa to commemorate paying off all debts of the Nepalese people. The epoch commemorates this historic event of financial liberation.",
            "usage": "Official national calendar of Nepal, used for administrative, religious, and civil purposes alongside Vikram Samvat.",
        },
    }

    if era_lower == "kali" or era_lower == "kali_yuga":
        return era_data["kali"]
    elif era_lower == "vikram_samvat" or era_lower == "vikram":
        return era_data["vikram_samvat"]
    elif era_lower == "shalivahana_shaka" or era_lower == "shaka":
        return era_data["shalivahana_shaka"]
    elif era_lower == "nepal_sambat" or era_lower == "nepal":
        return era_data["nepal_sambat"]
    else:
        raise ValueError(f"Unknown era: {era}")
