"""
Surya-Siddhanta Geographic Location Support
===========================================

Provides utilities for adjusting calculations based on geographic location.

IMPORTANT: All base calculations in Surya Siddhanta are performed for Ujjain (23.18°N, 75.76°E),
which was the prime meridian for ancient Indian astronomy. This module provides tools to
adjust time-based calculations for other geographic locations.

The primary adjustment is for longitude differences, which affect local sunrise/sunset times
and thus the civil day boundaries used in traditional calendars.

Reference: "The Calendars of India" by Vinod K. Mishra, Section 5.4
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List, Dict, Any


@dataclass
class Location:
    """
    Represents a geographic location with coordinates and timezone information.

    Attributes:
        name: Location name
        latitude: Latitude in degrees (positive = North, negative = South)
        longitude: Longitude in degrees (positive = East, negative = West)
        timezone_offset: Optional UTC offset in hours (e.g., 5.5 for IST)
        timezone_name: Optional IANA timezone name (e.g., "Asia/Kolkata")

    Note:
        timezone_offset is primarily for display and backward compatibility.
        For accurate timezone handling with DST support, use timezone_name.
    """

    name: str
    latitude: float
    longitude: float
    timezone_offset: Optional[float] = None
    timezone_name: Optional[str] = None

    def __str__(self) -> str:
        lat_dir = "N" if self.latitude >= 0 else "S"
        lon_dir = "E" if self.longitude >= 0 else "W"
        tz_str = ""
        if self.timezone_name:
            tz_str = f", {self.timezone_name}"
        elif self.timezone_offset:
            tz_str = f", UTC{self.timezone_offset:+.1f}"
        return f"{self.name} ({abs(self.latitude):.2f}°{lat_dir}, {abs(self.longitude):.2f}°{lon_dir}{tz_str})"


# ============================================================================
# Location Data Loading
# ============================================================================


def _load_location_data() -> Dict[str, Location]:
    """Load location data from assets/locations.json"""
    # Find the locations.json file
    # It should be in assets/ relative to the package root
    current_file = Path(__file__)
    package_root = current_file.parent.parent  # Go up to surya_siddhanta/
    json_path = package_root.parent / "assets" / "locations.json"

    if not json_path.exists():
        raise FileNotFoundError(
            f"Location data file not found at {json_path}. "
            f"Please ensure assets/locations.json exists."
        )

    with open(json_path, "r", encoding="utf-8") as f:
        location_data = json.load(f)

    # Build location objects and index
    locations_by_name = {}
    for loc_data in location_data:
        loc = Location(
            name=loc_data["name"],
            latitude=loc_data["latitude"],
            longitude=loc_data["longitude"],
            timezone_offset=loc_data.get("timezone_offset"),
            timezone_name=loc_data.get("timezone_name"),
        )
        # Store by normalized name (lowercase, first word/phrase before parenthesis)
        normalized_name = loc_data["name"].split("(")[0].strip().lower()
        locations_by_name[normalized_name] = loc

    return locations_by_name


# ============================================================================
# Location Registry
# ============================================================================

# Dictionary of all predefined locations for easy lookup
# Loaded at module import time
LOCATIONS: Dict[str, Location] = _load_location_data()


# ============================================================================
# Reference Location (as per Surya Siddhanta)
# ============================================================================

# [Ch. XIII, v.16-17] Ujjain (Avanti) is the reference prime meridian
# Modern coordinates: 23.18°N, 75.76°E
# All Surya Siddhanta calculations are performed for this location
UJJAIN: Location = LOCATIONS["ujjain"]


def get_location_by_name(name: str) -> Location:
    """
    Get a predefined location by name.

    Args:
        name: Location name (case-insensitive)

    Returns:
        Location object

    Raises:
        ValueError: If location is not found

    Example:
        >>> loc = get_location_by_name("mumbai")
        >>> print(loc)
        Mumbai (19.08°N, 72.88°E, Asia/Kolkata)
    """
    name_lower = name.lower().strip()

    if name_lower not in LOCATIONS:
        available = ", ".join(sorted(LOCATIONS.keys()))
        raise ValueError(f"Unknown location: {name}. Available locations: {available}")

    return LOCATIONS[name_lower]


def list_available_locations() -> list[str]:
    """
    Get a list of all available predefined locations.

    Returns:
        Sorted list of location names
    """
    return sorted(LOCATIONS.keys())


def get_all_locations() -> List[Location]:
    """
    Get all available locations.

    Returns:
        List of all Location objects
    """
    return list(LOCATIONS.values())


# ============================================================================
# Time Adjustment Functions
# ============================================================================


def calculate_longitude_correction(location: Location) -> float:
    """
    Calculate the time correction needed for a location's longitude.

    Surya Siddhanta calculations are for Ujjain (75.76°E). For any other
    longitude, we need to adjust the time to account for the difference
    in local solar time.

    The correction is based on:
    - Earth rotates 360° in 24 hours
    - Therefore, 1° of longitude = 4 minutes of time
    - Locations east of Ujjain experience sunrise earlier
    - Locations west of Ujjain experience sunrise later

    Args:
        location: Geographic location

    Returns:
        Time correction in days (positive for east, negative for west)

    Example:
        >>> mumbai = get_location_by_name("mumbai")
        >>> correction = calculate_longitude_correction(mumbai)
        >>> # Mumbai is west of Ujjain, so correction is negative
    """
    # Calculate longitude difference from Ujjain
    longitude_diff = location.longitude - UJJAIN.longitude

    # Convert to time: 1° = 4 minutes
    time_correction_minutes = longitude_diff * 4.0

    # Convert to days
    time_correction_days = time_correction_minutes / (24.0 * 60.0)

    return time_correction_days


def adjust_ahargana_for_location(ahargana: float, location: Location) -> float:
    """
    Adjust Ahargana (day count) for a specific geographic location.

    This function applies the longitude correction to adjust the time for
    local sunrise, which affects civil day boundaries in traditional calendars.

    IMPORTANT: This is a WRAPPER function. The core Surya Siddhanta calculations
    remain Ujjain-centric. Use this wrapper when you need location-specific results.

    Args:
        ahargana: Base Ahargana (days since Kali Yuga epoch) for Ujjain
        location: Target geographic location

    Returns:
        Adjusted Ahargana for the specified location

    Example:
        >>> from ..time.conversions import gregorian_to_jdn, days_since_kali
        >>> jdn = gregorian_to_jdn(2024, 4, 15)
        >>> ahargana = days_since_kali(jdn)
        >>> # Get adjusted ahargana for Mumbai
        >>> mumbai = get_location_by_name("mumbai")
        >>> ahargana_mumbai = adjust_ahargana_for_location(ahargana, mumbai)
    """
    correction = calculate_longitude_correction(location)
    return ahargana + correction


def get_location_offset_info(location: Location) -> dict:
    """
    Get detailed information about a location's offset from Ujjain.

    Returns timing information useful for understanding how calendar
    calculations differ from the Ujjain reference.

    Args:
        location: Geographic location

    Returns:
        Dictionary with offset information

    Example:
        >>> mumbai = get_location_by_name("mumbai")
        >>> info = get_location_offset_info(mumbai)
        >>> print(f"Time difference: {info['offset_minutes']:.1f} minutes")
    """
    longitude_diff = location.longitude - UJJAIN.longitude
    latitude_diff = location.latitude - UJJAIN.latitude

    time_correction_minutes = longitude_diff * 4.0
    time_correction_days = calculate_longitude_correction(location)

    # Determine direction
    if longitude_diff > 0:
        direction = "east"
        timing = "earlier"
    elif longitude_diff < 0:
        direction = "west"
        timing = "later"
    else:
        direction = "same meridian"
        timing = "same time"

    return {
        "location": str(location),
        "reference": str(UJJAIN),
        "longitude_diff_degrees": longitude_diff,
        "latitude_diff_degrees": latitude_diff,
        "offset_minutes": time_correction_minutes,
        "offset_days": time_correction_days,
        "direction": direction,
        "timing": timing,
        "description": f"{location.name} is {abs(longitude_diff):.2f}° {direction} of Ujjain, "
        f"sunrise occurs {abs(time_correction_minutes):.1f} minutes {timing}",
    }


# ============================================================================
# Usage Documentation
# ============================================================================


def print_usage_example():
    """
    Print an example of how to use geographic location adjustments.

    This is for documentation and educational purposes.
    """
    example = """
Geographic Location Adjustment - Usage Example
==============================================

The Surya Siddhanta calculations are performed for Ujjain (23.18°N, 75.76°E).
To get accurate results for other locations, use the adjustment functions:

Example 1: Get Tithi for Mumbai
--------------------------------
from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali
from surya_siddhanta.calendar.calendar import get_tithi
from surya_siddhanta.geography.location import get_location_by_name, adjust_ahargana_for_location

# Convert date to Ahargana (for Ujjain)
jdn = gregorian_to_jdn(2024, 4, 15)
ahargana = days_since_kali(jdn)

# Get Mumbai location and adjust
mumbai = get_location_by_name("mumbai")
ahargana_mumbai = adjust_ahargana_for_location(ahargana, mumbai)

# Calculate Tithi for Mumbai
tithi = get_tithi(ahargana_mumbai)
print(f"Tithi in Mumbai: {tithi}")

Example 2: Compare locations
-----------------------------
locations = ["ujjain", "delhi", "mumbai", "chennai", "kolkata"]

for loc_name in locations:
    loc = get_location_by_name(loc_name)
    info = get_location_offset_info(loc)
    print(f"{loc.name}: {info['offset_minutes']:.1f} minutes {info['timing']}")

Example 3: Custom location
---------------------------
# Create a custom location
my_location = Location(
    name="My City",
    latitude=20.0,
    longitude=78.0,
    timezone_offset=5.5
)

ahargana_custom = adjust_ahargana_for_location(ahargana, my_location)
"""
    print(example)
