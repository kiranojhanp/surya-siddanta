"""
Timezone Support for Surya-Siddhanta
====================================

Provides timezone-aware datetime conversion utilities using location data
from assets/locations.json.
"""

from datetime import datetime, timezone, timedelta
from typing import Optional

# Import location data from geography module
from ..geography.location import get_all_locations, get_location_by_name, Location


def get_timezone_offset(location_name: str) -> float:
    """
    Get the UTC offset in hours for a location by name.

    This returns the offset from the location data. Note that this is a standard
    offset and may not account for daylight saving time at a specific date.

    Args:
        location_name: Location name (e.g., "Mumbai", "Kathmandu")

    Returns:
        UTC offset in hours (e.g., 5.5 for IST)

    Raises:
        ValueError: If location name is not found

    Examples:
        >>> get_timezone_offset("Mumbai")
        5.5
        >>> get_timezone_offset("Kathmandu")
        5.75
    """
    location = get_location_by_name(location_name)
    if location.timezone_offset is None:
        raise ValueError(f"Timezone offset not available for location: {location_name}")

    return location.timezone_offset


def get_timezone_name(location_name: str) -> str:
    """
    Get the IANA timezone name for a location.

    Args:
        location_name: Location name (e.g., "Mumbai", "Kathmandu")

    Returns:
        IANA timezone name (e.g., "Asia/Kolkata", "Asia/Kathmandu")

    Raises:
        ValueError: If location not found or timezone name not available

    Examples:
        >>> get_timezone_name("Mumbai")
        'Asia/Kolkata'
        >>> get_timezone_name("Kathmandu")
        'Asia/Kathmandu'
    """
    location = get_location_by_name(location_name)
    if location.timezone_name is None:
        raise ValueError(f"Timezone name not available for location: {location_name}")

    return location.timezone_name


def get_timezone_offset_hours(
    dt: datetime, location_name: str, use_dst: bool = True
) -> float:
    """
    Get the UTC offset in hours for a given datetime at a specific location.

    If DST support is enabled and the system supports it (Python 3.9+ or pytz),
    it will calculate the actual offset for the given datetime including DST.

    Args:
        dt: A datetime object (can be naive or aware)
        location_name: Location name (e.g., "Mumbai", "Kathmandu") or IANA timezone name (e.g., "Asia/Kolkata")
        use_dst: Whether to use DST-aware calculation (requires Python 3.9+ or pytz)

    Returns:
        UTC offset in hours (e.g., 5.5 for IST)

    Raises:
        ValueError: If location or timezone not found

    Examples:
        >>> from datetime import datetime
        >>> dt = datetime(2024, 1, 15, 14, 30)
        >>> get_timezone_offset_hours(dt, "Mumbai")
        5.5
        >>> get_timezone_offset_hours(dt, "Asia/Kolkata")
        5.5
    """
    # Check if location_name is an IANA timezone string (contains '/')
    if "/" in location_name:
        tz_name = location_name
        base_offset = None
    else:
        location = get_location_by_name(location_name)

        if location.timezone_offset is None:
            raise ValueError(
                f"Timezone offset not available for location: {location_name}"
            )

        base_offset = location.timezone_offset

        # If no timezone name available, return base offset
        if location.timezone_name is None:
            return base_offset

        # Try to use system timezone support for DST-aware calculation
        tz_name = location.timezone_name

    try:
        # Try zoneinfo (Python 3.9+)
        from zoneinfo import ZoneInfo

        tz = ZoneInfo(tz_name)
        if dt.tzinfo is None:
            aware_dt = dt.replace(tzinfo=tz)
        else:
            aware_dt = dt.astimezone(tz)
        offset = aware_dt.utcoffset()
        if offset is not None:
            return offset.total_seconds() / 3600.0
    except (ImportError, Exception):
        pass

    try:
        # Try pytz fallback
        import pytz  # type: ignore

        tz = pytz.timezone(tz_name)
        if dt.tzinfo is None:
            aware_dt = tz.localize(dt)
        else:
            aware_dt = dt.astimezone(tz)
        offset = aware_dt.utcoffset()
        if offset is not None:
            return offset.total_seconds() / 3600.0
    except (ImportError, Exception):
        pass

    # Fallback: return base offset
    return base_offset


def localize_datetime(dt: datetime, location_name: str) -> datetime:
    """
    Convert a naive datetime to a timezone-aware datetime for a given location.

    If the datetime is already timezone-aware, it will be converted to the
    specified timezone. Requires Python 3.9+ or pytz for full support.

    Args:
        dt: A datetime object (naive or aware)
        location_name: Location name (e.g., "Mumbai", "Kathmandu")

    Returns:
        Timezone-aware datetime object

    Raises:
        ValueError: If location not found or system doesn't support timezone operations

    Examples:
        >>> from datetime import datetime
        >>> dt = datetime(2024, 1, 15, 14, 30)
        >>> aware_dt = localize_datetime(dt, "Mumbai")
        >>> print(aware_dt.tzinfo)
        Asia/Kolkata
    """
    location = get_location_by_name(location_name)

    if location.timezone_name is None:
        raise ValueError(f"Timezone name not available for location: {location_name}")

    tz_name = location.timezone_name

    try:
        from zoneinfo import ZoneInfo

        tz = ZoneInfo(tz_name)
        if dt.tzinfo is None:
            return dt.replace(tzinfo=tz)
        else:
            return dt.astimezone(tz)
    except (ImportError, Exception):
        pass

    try:
        import pytz  # type: ignore

        tz = pytz.timezone(tz_name)
        if dt.tzinfo is None:
            return tz.localize(dt)
        else:
            return dt.astimezone(tz)
    except (ImportError, Exception):
        pass

    raise ValueError(
        "Timezone localization not available. "
        "Please install Python 3.9+ (for zoneinfo) or install pytz package."
    )


def datetime_to_utc(dt: datetime, location_name: Optional[str] = None) -> datetime:
    """
    Convert a datetime to UTC.

    Args:
        dt: A datetime object (naive or aware)
        location_name: Location name if dt is naive (e.g., "Mumbai", "Kathmandu")
                       If dt is already aware, this parameter is ignored.

    Returns:
        Timezone-aware datetime in UTC

    Raises:
        ValueError: If dt is naive and location_name is not provided

    Examples:
        >>> from datetime import datetime
        >>> # Naive datetime with location name
        >>> dt = datetime(2024, 1, 15, 14, 30)
        >>> utc_dt = datetime_to_utc(dt, "Mumbai")
        >>> print(utc_dt)  # 2024-01-15 09:00:00+00:00

        >>> # Already aware datetime
        >>> aware_dt = localize_datetime(dt, "Mumbai")
        >>> utc_dt = datetime_to_utc(aware_dt)
    """
    if dt.tzinfo is None:
        if location_name is None:
            raise ValueError("Naive datetime requires location_name parameter")
        dt = localize_datetime(dt, location_name)

    return dt.astimezone(timezone.utc)


def create_fixed_offset_timezone(
    offset_hours: float, name: Optional[str] = None
) -> timezone:
    """
    Create a fixed UTC offset timezone.

    Useful for simple UTC offset handling without full timezone database.
    Does NOT handle daylight saving time.

    Args:
        offset_hours: Hours from UTC (e.g., 5.5 for IST, -5.0 for EST)
        name: Optional name for the timezone (default: "UTC+X.X" or "UTC-X.X")

    Returns:
        datetime.timezone object with fixed offset

    Examples:
        >>> ist = create_fixed_offset_timezone(5.5, "IST")
        >>> dt = datetime(2024, 1, 15, 14, 30, tzinfo=ist)
        >>> print(dt)  # 2024-01-15 14:30:00+05:30
    """
    offset = timedelta(hours=offset_hours)
    if name is None:
        name = f"UTC{offset_hours:+.1f}"
    return timezone(offset, name=name)


# Pre-create common timezone constants
INDIAN_STANDARD_TIME = create_fixed_offset_timezone(5.5, "IST")
NEPAL_TIME = create_fixed_offset_timezone(5.75, "NPT")
