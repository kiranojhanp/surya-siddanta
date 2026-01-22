"""
Surya-Siddhanta Time Keeping
============================

Implements time cycles, Ahargana (count of days), and epoch computations.
"""

from dataclasses import dataclass
from datetime import datetime
from math import floor
from typing import Optional, Tuple, TYPE_CHECKING
import juliandate as jd
from timezonefinder import TimezoneFinder

if TYPE_CHECKING:
    from ..geography.location import Location

tz_finder = TimezoneFinder()

# ============================================================================
# Epoch Definition
# ============================================================================

# [Ch. I, v.57] Kali Yuga epoch (starting point for all calculations)
# Midnight at Ujjain, beginning of Friday, Feb 18, 3102 BCE (Julian calendar)
# Julian Day Number: 588,465.5
# The Surya Siddhanta calculates from the beginning of creation (Kalpa),
# but for practical purposes we anchor to the Kali Yuga epoch
KALI_EPOCH_JDN = 588465.5


def gregorian_to_jdn(
    year: int,
    month: int,
    day: int,
    hour: int = 12,
    minute: int = 0,
    second: int = 0,
    timezone_offset: float = 0.0,
) -> float:
    """
    Convert Gregorian/Julian date with time to Julian Day Number (JDN).

    Uses the juliandate library for accurate conversion. Handles timezone
    conversion to UTC automatically.

    Args:
        year: Year (negative for BCE)
        month: Month (1-12)
        day: Day of month (1-31)
        hour: Hour of day (0-23, default: 12 for noon)
        minute: Minute (0-59, default: 0)
        second: Second (0-59, default: 0)
        timezone_offset: Hours from UTC (e.g., IST = 5.5, EST = -5.0, default: 0.0)

    Returns:
        Julian Day Number (JDN) in Universal Time (UT)

    Examples:
        >>> # Date only (defaults to noon UTC)
        >>> gregorian_to_jdn(2024, 1, 15)
        2460325.0

        >>> # Date and time in UTC
        >>> gregorian_to_jdn(2024, 1, 15, 14, 30, 0)
        2460325.104166667

        >>> # Date and time in IST (UTC+5:30)
        >>> gregorian_to_jdn(2024, 1, 15, 14, 30, 0, timezone_offset=5.5)
        2460324.875  # Converts to UTC (09:00)
    """
    # Convert local time to UTC by subtracting timezone offset
    utc_hour = hour - timezone_offset

    # Handle day boundary crossings
    utc_day = day
    utc_month = month
    utc_year = year

    if utc_hour < 0:
        # Time went to previous day
        utc_hour += 24
        utc_day -= 1
        if utc_day < 1:
            # Need to go to previous month
            utc_month -= 1
            if utc_month < 1:
                utc_month = 12
                utc_year -= 1
            # Days in month (simplified - juliandate will handle edge cases)
            days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
            utc_day = days_in_month[utc_month - 1]
    elif utc_hour >= 24:
        # Time went to next day
        utc_hour -= 24
        utc_day += 1
        # Let juliandate handle month/year rollover by using a simpler approach
        # We'll use the JDN arithmetic instead
        pass  # Handle via JDN offset below

    # For simplicity with day rollover, use fractional day approach
    # Calculate base JDN at midnight
    jdn_base = jd.from_gregorian(year, month, day, 0, 0, 0)

    # Add fractional day for the time (already in UTC)
    hour_fraction = (hour - timezone_offset) / 24.0
    minute_fraction = minute / (24.0 * 60.0)
    second_fraction = second / (24.0 * 60.0 * 60.0)

    jdn = jdn_base + hour_fraction + minute_fraction + second_fraction

    return jdn


def jdn_to_gregorian(jdn_value: float) -> Tuple[int, int, int]:
    """
    Convert Julian Day Number (JDN) to a Gregorian date.

    Uses the juliandate library for accurate conversion.

    Args:
        jdn_value: The Julian Day Number.

    Returns:
        Tuple[int, int, int]: A tuple containing the year, month, and day.
    """
    # juliandate returns a tuple: (year, month, day, hour, minute, second)
    date_tuple = jd.to_gregorian(jdn_value)
    return int(date_tuple[0]), int(date_tuple[1]), int(date_tuple[2])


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


def datetime_to_ahargana(
    dt: datetime,
    timezone_name: Optional[str] = None,
    location: Optional["Location"] = None,
) -> float:
    """
    Convert a Python datetime object to Ahargana with timezone support.

    This is a convenience function that handles timezone-aware and naive
    datetime objects, converting them to Ahargana (days since Kali Yuga epoch).

    Args:
        dt: Python datetime object (naive or timezone-aware)
        timezone_name: IANA timezone name (e.g., "Asia/Kolkata") for naive datetimes
        location: Location object with timezone information (alternative to timezone_name)

    Returns:
        Ahargana (days since Kali Yuga epoch) as float with fractional day precision

    Raises:
        ValueError: If dt is naive and neither timezone_name nor location is provided

    Examples:
        >>> from datetime import datetime
        >>> # Using timezone-aware datetime
        >>> from surya_siddhanta.time.timezones import INDIAN_STANDARD_TIME
        >>> dt = datetime(2024, 1, 15, 14, 30, 0, tzinfo=INDIAN_STANDARD_TIME)
        >>> ahargana = datetime_to_ahargana(dt)

        >>> # Using naive datetime with timezone name
        >>> dt = datetime(2024, 1, 15, 14, 30, 0)
        >>> ahargana = datetime_to_ahargana(dt, timezone_name="Asia/Kolkata")

        >>> # Using location object
        >>> from surya_siddhanta.geography.location import get_location_by_name
        >>> mumbai = get_location_by_name("mumbai")
        >>> ahargana = datetime_to_ahargana(dt, location=mumbai)

    Note:
        The returned Ahargana includes fractional days for time-of-day precision.
        For example, ahargana = 1867100.5 represents noon on that day.
    """
    # Determine timezone offset
    timezone_offset = 0.0

    if dt.tzinfo is not None:
        # Datetime is timezone-aware
        utc_offset = dt.utcoffset()
        if utc_offset is not None:
            timezone_offset = utc_offset.total_seconds() / 3600.0
    elif timezone_name is not None:
        # Use provided timezone name
        from .timezones import get_timezone_offset_hours

        timezone_offset = get_timezone_offset_hours(dt, timezone_name)
    elif location is not None:
        if hasattr(location, "latitude") and hasattr(location, "longitude"):
            timezone_str = tz_finder.timezone_at(
                lat=location.latitude, lng=location.longitude
            )
            if timezone_str is None:
                raise ValueError(
                    f"Could not determine timezone for coordinates ({location.latitude}, {location.longitude})"
                )
            from .timezones import get_timezone_offset_hours

            timezone_offset = get_timezone_offset_hours(dt, timezone_str)
        elif (
            hasattr(location, "timezone_offset")
            and location.timezone_offset is not None
        ):
            timezone_offset = location.timezone_offset
        else:
            raise ValueError(
                "Location does not have latitude/longitude coordinates or timezone information. "
                "Please provide a location with lat/lon data or timezone_name."
            )
    else:
        raise ValueError(
            "Naive datetime requires either timezone_name or location parameter. "
            "For UTC, use dt.replace(tzinfo=timezone.utc)"
        )

    # Convert to JDN
    jdn = gregorian_to_jdn(
        dt.year,
        dt.month,
        dt.day,
        dt.hour,
        dt.minute,
        dt.second,
        timezone_offset,
    )

    # Convert to Ahargana
    return days_since_kali(jdn)


# ============================================================================
# Lunar Periodicities
# ============================================================================
# Reference: "The Calendars of India" by Vinod K. Mishra, Chapter 2.2

# Astronomical constants for lunar cycles (modern values in days)
SYNODIC_MONTH = 29.530588  # New moon to new moon
SIDEREAL_MONTH = 27.321661  # Moon's orbital period relative to stars
ANOMALISTIC_MONTH = 27.554550  # Perigee to perigee (elliptical orbit)
DRACONIC_MONTH = 27.212221  # Node to node (eclipse cycle)
TROPICAL_MONTH = 27.321582  # Relative to vernal equinox


def get_moon_phase_fraction(ahargana: float) -> float:
    """
    Get the Moon's phase as a fraction of the synodic cycle.

    Returns a value from 0.0 (new moon) to 1.0 (just before next new moon).
    0.5 represents full moon.

    This uses the synodic month period to calculate the Moon's phase
    independent of the tithi calculation (which uses Sun-Moon longitude).

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Moon phase fraction (0.0 = new moon, 0.5 = full moon, 1.0 = next new moon)

    Example:
        >>> # Approximate calculation - actual implementation uses mean motions
        >>> ahargana = 1867100.0
        >>> phase = get_moon_phase_fraction(ahargana)
        >>> if phase < 0.1 or phase > 0.9:
        ...     print("Near new moon")
        ... elif 0.4 < phase < 0.6:
        ...     print("Near full moon")
    """
    # Use the tithi to determine phase
    # Import here to avoid circular dependency
    from ..calendar.calendar import get_tithi

    tithi = get_tithi(ahargana)
    # Tithi 1-15 is waxing (new to full), 16-30 is waning (full to new)
    # Convert to 0.0-1.0 scale
    phase_fraction = (tithi - 1.0) / 30.0

    return phase_fraction


def get_moon_sidereal_position_fraction(ahargana: float) -> float:
    """
    Get the Moon's position in its sidereal orbit as a fraction.

    Returns the Moon's position in its orbit around Earth relative to
    the background stars, as a fraction from 0.0 to 1.0.

    The sidereal month (27.32 days) is shorter than the synodic month
    (29.53 days) because Earth is also moving around the Sun.

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Sidereal position fraction (0.0-1.0)
    """
    # Import here to avoid circular dependency
    from ..celestial.moon import true_longitude_moon

    moon_long = true_longitude_moon(ahargana)
    # Convert longitude (0-360°) to fraction (0.0-1.0)
    return moon_long / 360.0


def get_lunar_anomaly_fraction(ahargana: float) -> float:
    """
    Get the Moon's position in its anomalistic cycle (perigee to perigee).

    The anomalistic month (27.55 days) governs the Moon's varying distance
    from Earth. At perigee, the Moon is closest and appears largest.
    At apogee, it is farthest and appears smallest.

    This variation in apparent size is crucial for determining eclipse types:
    - Total solar eclipse: Moon at perigee (large apparent size)
    - Annular solar eclipse: Moon at apogee (small apparent size)

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Anomalistic position fraction (0.0 = perigee, 0.5 = apogee, 1.0 = next perigee)
    """
    # Calculate using Surya Siddhanta's apogee revolutions
    from ..core.constants import DAYS_PER_MAHAYUGA, REV_MOON_APSIS

    # Moon's apogee position progresses through the zodiac
    # Calculate how many complete anomalistic cycles have elapsed
    cycles_per_day = REV_MOON_APSIS / DAYS_PER_MAHAYUGA
    total_cycles = ahargana * cycles_per_day

    # Get fractional part (0.0-1.0)
    fraction = total_cycles - floor(total_cycles)

    return fraction


def get_draconic_position_fraction(ahargana: float) -> float:
    """
    Get the Moon's position in its draconic cycle (node to node).

    The draconic month (27.21 days) governs when eclipses can occur.
    Eclipses only happen when the Moon is near one of its nodes
    (where Moon's orbit crosses the ecliptic plane).

    Returns:
        0.0 = ascending node crossing
        0.5 = descending node crossing
        1.0 = next ascending node

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Draconic position fraction (0.0-1.0)
    """
    # Calculate using Surya Siddhanta's node revolutions (retrograde)
    from ..core.constants import DAYS_PER_MAHAYUGA, REV_MOON_NODE

    # Moon's nodes regress (move backward) through the zodiac
    # Calculate how many complete draconic cycles have elapsed
    cycles_per_day = REV_MOON_NODE / DAYS_PER_MAHAYUGA
    total_cycles = ahargana * cycles_per_day

    # Get fractional part (0.0-1.0)
    fraction = total_cycles - floor(total_cycles)

    return fraction


def is_eclipse_season(ahargana: float, tolerance: float = 0.1) -> bool:
    """
    Check if the current time is within an eclipse season.

    Eclipse seasons occur when the Sun is near one of the Moon's nodes.
    During these periods (roughly every 173 days), solar and lunar eclipses
    are possible.

    This is a simplified check using the draconic cycle position.

    Args:
        ahargana: Days since Kali Yuga epoch
        tolerance: How close to node (0.0-0.5, default 0.1 = ±10% of cycle)

    Returns:
        True if within eclipse season, False otherwise

    Example:
        >>> ahargana = 1867100.0
        >>> if is_eclipse_season(ahargana):
        ...     print("Eclipses are possible this month")
    """
    draconic_pos = get_draconic_position_fraction(ahargana)

    # Check if near ascending node (0.0) or descending node (0.5)
    near_ascending = draconic_pos < tolerance or draconic_pos > (1.0 - tolerance)
    near_descending = abs(draconic_pos - 0.5) < tolerance

    return near_ascending or near_descending


def get_saros_cycle_info(ahargana: float) -> dict:
    """
    Get information about the Saros cycle at the given time.

    The Saros is an eclipse cycle of approximately 6585.32 days (18 years 11 days).
    After one Saros, the Sun, Moon, and lunar nodes return to nearly the same
    relative positions, causing eclipses to repeat with similar characteristics.

    Saros relationship:
    - 223 synodic months ≈ 6585.32 days
    - 239 anomalistic months ≈ 6585.54 days
    - 242 draconic months ≈ 6585.36 days

    Reference: "The Calendars of India" Appendix E

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Dictionary with Saros cycle information
    """
    SAROS_PERIOD_DAYS = 6585.32  # 18 years 10.32 days (or 11.32 with leap years)

    # Calculate position in current Saros cycle
    total_saros_cycles = ahargana / SAROS_PERIOD_DAYS
    current_cycle = int(total_saros_cycles)
    fraction_complete = total_saros_cycles - current_cycle
    days_into_cycle = fraction_complete * SAROS_PERIOD_DAYS
    days_until_next = SAROS_PERIOD_DAYS - days_into_cycle

    return {
        "saros_number": current_cycle,
        "fraction_complete": fraction_complete,
        "days_into_cycle": days_into_cycle,
        "days_until_next_saros": days_until_next,
        "years_into_cycle": days_into_cycle / 365.25,
        "description": f"Saros cycle {current_cycle}, {fraction_complete * 100:.1f}% complete",
    }


def get_all_lunar_periodicities(ahargana: float) -> dict:
    """
    Get all lunar periodicities at once for comprehensive analysis.

    Returns fractional positions (0.0-1.0) for all major lunar cycles:
    - Synodic: Phase (new moon to new moon)
    - Sidereal: Orbital position (relative to stars)
    - Anomalistic: Distance variation (perigee to perigee)
    - Draconic: Eclipse potential (node to node)

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Dictionary with all lunar cycle fractions

    Example:
        >>> ahargana = 1867100.0
        >>> cycles = get_all_lunar_periodicities(ahargana)
        >>> print(f"Moon phase: {cycles['synodic']*100:.1f}%")
        >>> print(f"Eclipse season: {cycles['eclipse_season']}")
    """
    return {
        "synodic": get_moon_phase_fraction(ahargana),
        "sidereal": get_moon_sidereal_position_fraction(ahargana),
        "anomalistic": get_lunar_anomaly_fraction(ahargana),
        "draconic": get_draconic_position_fraction(ahargana),
        "eclipse_season": is_eclipse_season(ahargana),
        "saros_info": get_saros_cycle_info(ahargana),
    }
