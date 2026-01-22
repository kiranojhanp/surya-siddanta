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

from dataclasses import dataclass
from typing import Optional


@dataclass
class Location:
    """
    Represents a geographic location with coordinates.

    Attributes:
        name: Location name
        latitude: Latitude in degrees (positive = North, negative = South)
        longitude: Longitude in degrees (positive = East, negative = West)
        timezone_offset: Optional UTC offset in hours (for display purposes)
    """

    name: str
    latitude: float
    longitude: float
    timezone_offset: Optional[float] = None

    def __str__(self) -> str:
        lat_dir = "N" if self.latitude >= 0 else "S"
        lon_dir = "E" if self.longitude >= 0 else "W"
        tz_str = f", UTC{self.timezone_offset:+.1f}" if self.timezone_offset else ""
        return f"{self.name} ({abs(self.latitude):.2f}°{lat_dir}, {abs(self.longitude):.2f}°{lon_dir}{tz_str})"


# ============================================================================
# Reference Location (as per Surya Siddhanta)
# ============================================================================

# [Ch. XIII, v.16-17] Ujjain (Avanti) is the reference prime meridian
# Modern coordinates: 23.18°N, 75.76°E
# All Surya Siddhanta calculations are performed for this location
UJJAIN = Location(
    name="Ujjain (Avanti)",
    latitude=23.18,
    longitude=75.76,
    timezone_offset=5.5,  # IST
)


# ============================================================================
# Major Indian Cities (Historical & Modern)
# ============================================================================

# Historical astronomical centers
VARANASI = Location(
    name="Varanasi (Kashi)", latitude=25.32, longitude=82.97, timezone_offset=5.5
)

MATHURA = Location(name="Mathura", latitude=27.49, longitude=77.67, timezone_offset=5.5)

KURUKSHETRA = Location(
    name="Kurukshetra", latitude=29.97, longitude=76.88, timezone_offset=5.5
)

# Modern major cities
DELHI = Location(name="Delhi", latitude=28.61, longitude=77.21, timezone_offset=5.5)

MUMBAI = Location(name="Mumbai", latitude=19.08, longitude=72.88, timezone_offset=5.5)

KOLKATA = Location(name="Kolkata", latitude=22.57, longitude=88.36, timezone_offset=5.5)

CHENNAI = Location(name="Chennai", latitude=13.08, longitude=80.27, timezone_offset=5.5)

BANGALORE = Location(
    name="Bangalore", latitude=12.97, longitude=77.59, timezone_offset=5.5
)

HYDERABAD = Location(
    name="Hyderabad", latitude=17.39, longitude=78.49, timezone_offset=5.5
)

AHMEDABAD = Location(
    name="Ahmedabad", latitude=23.02, longitude=72.57, timezone_offset=5.5
)

PUNE = Location(name="Pune", latitude=18.52, longitude=73.86, timezone_offset=5.5)

JAIPUR = Location(name="Jaipur", latitude=26.91, longitude=75.79, timezone_offset=5.5)

SURAT = Location(name="Surat", latitude=21.17, longitude=72.83, timezone_offset=5.5)

# South Indian temple cities
KANCHIPURAM = Location(
    name="Kanchipuram", latitude=12.83, longitude=79.70, timezone_offset=5.5
)

MADURAI = Location(name="Madurai", latitude=9.93, longitude=78.12, timezone_offset=5.5)

TIRUPATI = Location(
    name="Tirupati", latitude=13.63, longitude=79.42, timezone_offset=5.5
)

# Nepal
KATHMANDU = Location(
    name="Kathmandu",
    latitude=27.70,
    longitude=85.32,
    timezone_offset=5.75,  # NPT (UTC+5:45)
)

# Sri Lanka
COLOMBO = Location(name="Colombo", latitude=6.93, longitude=79.85, timezone_offset=5.5)


# ============================================================================
# Location Registry
# ============================================================================

# Dictionary of all predefined locations for easy lookup
LOCATIONS = {
    "ujjain": UJJAIN,
    "varanasi": VARANASI,
    "mathura": MATHURA,
    "kurukshetra": KURUKSHETRA,
    "delhi": DELHI,
    "mumbai": MUMBAI,
    "kolkata": KOLKATA,
    "chennai": CHENNAI,
    "bangalore": BANGALORE,
    "hyderabad": HYDERABAD,
    "ahmedabad": AHMEDABAD,
    "pune": PUNE,
    "jaipur": JAIPUR,
    "surat": SURAT,
    "kanchipuram": KANCHIPURAM,
    "madurai": MADURAI,
    "tirupati": TIRUPATI,
    "kathmandu": KATHMANDU,
    "colombo": COLOMBO,
}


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
        Mumbai (19.08°N, 72.88°E, UTC+5.5)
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
