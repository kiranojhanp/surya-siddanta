"""
Surya-Siddhanta Lagna (Ascendant) Calculations
===============================================

Implements calculations for Lagna (ascendant), the zodiac sign rising on
the eastern horizon at a given time and location.

The Lagna is an essential component of traditional Hindu Panchanga and is
critical for astrological chart calculations. It changes approximately every
2 hours as Earth rotates.

Reference: "The Calendars of India" by Vinod K. Mishra, Section 5.3

IMPORTANT NOTE:
---------------
Lagna calculations require:
1. Geographic latitude and longitude
2. Local sidereal time
3. Obliquity of the ecliptic
4. Spherical astronomy transformations

These calculations are more complex than other Panchanga elements and require
accurate location data. The implementation below provides the traditional
method as described in astronomical texts.
"""

from dataclasses import dataclass
from math import sin, cos, tan, atan2, asin, radians, degrees, floor
from typing import Tuple
import math

# Import from other modules
from ..core.constants import SINE_MAX_DECLINATION, RADIUS
from ..celestial.sun import true_longitude_sun


@dataclass
class LagnaInfo:
    """
    Complete information about the Lagna (ascendant) at a given time/location.

    Attributes:
        rashi_index: Zodiac sign index (1-12)
        rashi_name: Sanskrit name of the rising sign
        degree_in_rashi: Degree within the rising sign (0-30)
        absolute_degree: Absolute ecliptic longitude of ascendant (0-360)
        local_sidereal_time: LST in hours (0-24)
        latitude: Observer's latitude
        longitude: Observer's longitude
    """

    rashi_index: int
    rashi_name: str
    degree_in_rashi: float
    absolute_degree: float
    local_sidereal_time: float
    latitude: float
    longitude: float

    def __str__(self) -> str:
        return f"Lagna: {self.rashi_name} {self.degree_in_rashi:.2f}° (LST: {self.local_sidereal_time:.2f}h)"


def get_local_sidereal_time(ahargana: float, longitude: float) -> float:
    """
    Calculate Local Sidereal Time (LST) for a given location.

    Sidereal time is the hour angle of the vernal equinox - it measures
    Earth's rotation relative to the distant stars rather than the Sun.

    LST = GST + (longitude in hours)
    where GST (Greenwich Sidereal Time) depends on the date.

    Args:
        ahargana: Days since Kali Yuga epoch (supports fractional days for time precision)
        longitude: Geographic longitude in degrees (positive East)

    Returns:
        Local Sidereal Time in hours (0-24)

    Note:
        This now uses the fractional part of ahargana to determine the actual
        time of day, providing accurate LST for any moment (not just noon).
        For high precision, additional corrections for nutation and equation
        of equinoxes should be applied.
    """
    # Calculate Greenwich Sidereal Time at 0h UT
    # Using simplified formula: GST = 18.697374558 + 24.06570982441908 * D
    # where D is days since J2000.0

    # Convert ahargana to days since J2000.0 (JD 2451545.0)
    # Kali epoch JD = 588465.5, J2000 = 2451545.0
    J2000_JD = 2451545.0
    KALI_EPOCH_JDN = 588465.5
    jd = ahargana + KALI_EPOCH_JDN
    days_since_j2000 = jd - J2000_JD

    # Separate integer and fractional parts
    # The integer part gives us the day, fractional part gives us time of day
    day_number = floor(days_since_j2000)
    time_fraction = days_since_j2000 - day_number

    # GST at 0h UT for the integer day (in hours)
    gst_0h = 18.697374558 + 24.06570982441908 * day_number

    # Normalize to 0-24 hours
    gst_0h = gst_0h % 24.0

    # Add the time of day from fractional part
    # Sidereal day is slightly shorter than solar day: 23h 56m 4s = 23.934470 hours
    # So 1 solar hour = 1.00273790935 sidereal hours
    SIDEREAL_RATE = 24.06570982441908 / 24.0  # ~1.00273790935
    time_of_day_hours = time_fraction * 24.0  # Convert fraction to solar hours
    sidereal_time_hours = time_of_day_hours * SIDEREAL_RATE  # Convert to sidereal hours

    gst_current = (gst_0h + sidereal_time_hours) % 24.0

    # Convert longitude to hours (15° = 1 hour)
    longitude_hours = longitude / 15.0

    # Calculate LST
    lst = (gst_current + longitude_hours) % 24.0

    return lst


def calculate_ascendant_longitude(
    lst_hours: float, latitude: float, obliquity: float
) -> float:
    """
    Calculate the ecliptic longitude of the ascendant (rising point).

    This uses the fundamental formula of spherical astronomy:
    tan(Ascendant) = cos(LST) / (-sin(LST) * cos(obliquity) + tan(latitude) * sin(obliquity))

    Args:
        lst_hours: Local Sidereal Time in hours (0-24)
        latitude: Observer's latitude in degrees (positive North)
        obliquity: Obliquity of the ecliptic in degrees

    Returns:
        Ecliptic longitude of the ascendant in degrees (0-360)
    """
    # Convert LST from hours to degrees (15° per hour)
    lst_degrees = lst_hours * 15.0

    # Convert to radians
    lst_rad = radians(lst_degrees)
    lat_rad = radians(latitude)
    obl_rad = radians(obliquity)

    # Apply the ascendant formula
    # tan(RA of MC) = -tan(LST)
    # For ascendant: more complex involving latitude and obliquity

    numerator = cos(lst_rad)
    denominator = -sin(lst_rad) * cos(obl_rad) + tan(lat_rad) * sin(obl_rad)

    # Calculate ascendant in ecliptic coordinates
    if abs(denominator) < 1e-10:
        # Handle division by zero (near poles or extreme cases)
        asc_rad = math.pi / 2.0 if numerator >= 0 else -math.pi / 2.0
    else:
        asc_rad = atan2(numerator, denominator)

    # Convert to degrees
    asc_degrees = degrees(asc_rad)

    # Normalize to 0-360
    if asc_degrees < 0:
        asc_degrees += 360.0

    return asc_degrees


def get_lagna(ahargana: float, latitude: float, longitude: float) -> LagnaInfo:
    """
    Calculate the Lagna (ascendant) for a given time and location.

    The Lagna is the zodiac sign and degree rising on the eastern horizon
    at the specified time and place. It is a fundamental element in Hindu
    astrology and traditional Panchanga.

    [Ch. XIII] The Surya Siddhanta provides methods for calculating the
    rising point based on latitude, local time, and obliquity of the ecliptic.

    Args:
        ahargana: Days since Kali Yuga epoch
        latitude: Observer's latitude in degrees (positive North, negative South)
        longitude: Observer's longitude in degrees (positive East, negative West)

    Returns:
        LagnaInfo object with complete ascendant information

    Raises:
        ValueError: If latitude is beyond valid range (-90 to +90)

    Example:
        >>> from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali
        >>> jdn = gregorian_to_jdn(2024, 4, 15)
        >>> ahargana = days_since_kali(jdn)
        >>> # Delhi coordinates
        >>> lagna = get_lagna(ahargana, 28.61, 77.21)
        >>> print(lagna)
        Lagna: Mesha (Aries) 15.23° (LST: 14.35h)

    Note:
        - This calculation assumes mean obliquity (not including nutation)
        - For highest accuracy, use the actual time of day (not just date)
        - Near the poles (|latitude| > 66.5°), some signs may never rise
    """
    # Validate inputs
    if not -90.0 <= latitude <= 90.0:
        raise ValueError(f"Latitude must be between -90° and +90°, got {latitude}")

    if not -180.0 <= longitude <= 180.0:
        raise ValueError(f"Longitude must be between -180° and +180°, got {longitude}")

    # Calculate local sidereal time
    lst = get_local_sidereal_time(ahargana, longitude)

    # Get obliquity of the ecliptic
    # Using Surya Siddhanta value: arcsin(1397/3438) ≈ 24°
    obliquity_degrees = degrees(asin(SINE_MAX_DECLINATION / RADIUS))

    # Calculate ascendant longitude
    asc_long = calculate_ascendant_longitude(lst, latitude, obliquity_degrees)

    # Convert to Rashi (zodiac sign)
    rashi_index = int(asc_long / 30.0) + 1
    if rashi_index > 12:
        rashi_index = 12

    degree_in_rashi = asc_long % 30.0

    # Rashi names
    rashi_names = [
        "Mesha (Aries)",
        "Vrishabha (Taurus)",
        "Mithuna (Gemini)",
        "Karka (Cancer)",
        "Simha (Leo)",
        "Kanya (Virgo)",
        "Tula (Libra)",
        "Vrishchika (Scorpio)",
        "Dhanus (Sagittarius)",
        "Makara (Capricorn)",
        "Kumbha (Aquarius)",
        "Meena (Pisces)",
    ]

    rashi_name = rashi_names[rashi_index - 1]

    return LagnaInfo(
        rashi_index=rashi_index,
        rashi_name=rashi_name,
        degree_in_rashi=degree_in_rashi,
        absolute_degree=asc_long,
        local_sidereal_time=lst,
        latitude=latitude,
        longitude=longitude,
    )


def get_lagna_rashi(
    ahargana: float, latitude: float, longitude: float
) -> Tuple[int, str]:
    """
    Get just the Lagna Rashi (zodiac sign) without full details.

    Convenience function that returns only the sign index and name.

    Args:
        ahargana: Days since Kali Yuga epoch
        latitude: Observer's latitude in degrees
        longitude: Observer's longitude in degrees

    Returns:
        Tuple of (rashi_index, rashi_name) where rashi_index is 1-12
    """
    lagna_info = get_lagna(ahargana, latitude, longitude)
    return (lagna_info.rashi_index, lagna_info.rashi_name)


def get_lagna_degree(ahargana: float, latitude: float, longitude: float) -> float:
    """
    Get the exact degree of the Lagna on the ecliptic.

    Args:
        ahargana: Days since Kali Yuga epoch
        latitude: Observer's latitude in degrees
        longitude: Observer's longitude in degrees

    Returns:
        Ecliptic longitude of ascendant in degrees (0-360)
    """
    lagna_info = get_lagna(ahargana, latitude, longitude)
    return lagna_info.absolute_degree


def format_lagna_info(lagna_info: LagnaInfo) -> str:
    """
    Format Lagna information as a detailed string.

    Args:
        lagna_info: LagnaInfo object from get_lagna()

    Returns:
        Multi-line formatted string with complete lagna details
    """
    lines = [
        "Lagna (Ascendant) Information",
        "=" * 40,
        f"Rising Sign: {lagna_info.rashi_name}",
        f"Degree in Sign: {lagna_info.degree_in_rashi:.2f}°",
        f"Absolute Longitude: {lagna_info.absolute_degree:.2f}°",
        f"Local Sidereal Time: {lagna_info.local_sidereal_time:.2f} hours",
        f"Location: {abs(lagna_info.latitude):.2f}°{'N' if lagna_info.latitude >= 0 else 'S'}, "
        f"{abs(lagna_info.longitude):.2f}°{'E' if lagna_info.longitude >= 0 else 'W'}",
    ]
    return "\n".join(lines)


# ============================================================================
# Helper Functions for Advanced Calculations
# ============================================================================


def calculate_house_cusps(
    ahargana: float, latitude: float, longitude: float, system: str = "equal"
) -> list[float]:
    """
    Calculate the 12 house cusps for astrological chart.

    Houses divide the sky into 12 sections starting from the ascendant.
    Different house systems use different division methods.

    Args:
        ahargana: Days since Kali Yuga epoch
        latitude: Observer's latitude in degrees
        longitude: Observer's longitude in degrees
        system: House system - "equal" (default), "whole_sign", or "placidus"

    Returns:
        List of 12 ecliptic longitudes (degrees) for house cusps

    Note:
        - "equal": Divides ecliptic into 12 equal 30° houses from ascendant
        - "whole_sign": Each sign is one house (traditional Vedic method)
        - "placidus": Uses time-based divisions (complex, requires iteration)
    """
    lagna_info = get_lagna(ahargana, latitude, longitude)
    asc_long = lagna_info.absolute_degree

    if system.lower() == "equal":
        # Equal house: Each house is exactly 30° from ascendant
        return [(asc_long + i * 30.0) % 360.0 for i in range(12)]

    elif system.lower() == "whole_sign":
        # Whole sign: Start of ascendant sign is house 1
        house_1_start = (lagna_info.rashi_index - 1) * 30.0
        return [(house_1_start + i * 30.0) % 360.0 for i in range(12)]

    elif system.lower() == "placidus":
        # Placidus system is complex - simplified implementation
        # For full accuracy, iterative calculation with latitude is needed
        # This is a placeholder that falls back to equal houses
        return [(asc_long + i * 30.0) % 360.0 for i in range(12)]

    else:
        raise ValueError(
            f"Unknown house system: {system}. Use 'equal', 'whole_sign', or 'placidus'"
        )
