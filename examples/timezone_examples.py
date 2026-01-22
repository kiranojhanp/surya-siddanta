#!/usr/bin/env python3
"""
Timezone Support Examples
==========================

Demonstrates the new timezone-aware datetime conversion features added to
the Surya-Siddhanta library. Shows how to use modern datetime objects with
timezone information for astronomical calculations.
"""

from datetime import datetime
from surya_siddhanta.time.conversions import (
    gregorian_to_jdn,
    days_since_kali,
    datetime_to_ahargana,
)
from surya_siddhanta.time.timezones import (
    INDIAN_STANDARD_TIME,
    create_fixed_offset_timezone,
)
from surya_siddhanta.geography.location import get_location_by_name
from surya_siddhanta.calendar.calendar import (
    get_tithi,
    get_nakshatra,
    get_yoga,
    get_karana,
)
from surya_siddhanta.astrology.lagna import get_lagna, format_lagna_info


def example_1_basic_timezone_conversion():
    """Example 1: Basic timezone-aware date and time conversion."""
    print("=" * 70)
    print("Example 1: Basic Timezone Conversion")
    print("=" * 70)

    # Old way: Date only (defaults to noon UTC)
    print("\nOld way - Date only:")
    jdn_old = gregorian_to_jdn(2024, 1, 15)
    ahargana_old = days_since_kali(jdn_old)
    print(f"  Date: 2024-01-15")
    print(f"  JDN: {jdn_old:.6f}")
    print(f"  Ahargana: {ahargana_old:.6f}")

    # New way: Date and time with timezone
    print("\nNew way - Date and time with timezone (IST):")
    jdn_new = gregorian_to_jdn(2024, 1, 15, 14, 30, 0, timezone_offset=5.5)
    ahargana_new = days_since_kali(jdn_new)
    print(f"  Date/Time: 2024-01-15 14:30:00 IST")
    print(f"  JDN: {jdn_new:.6f}")
    print(f"  Ahargana: {ahargana_new:.6f}")
    print(f"  Difference: {(ahargana_new - ahargana_old) * 24:.2f} hours")
    print()


def example_2_python_datetime_objects():
    """Example 2: Using Python datetime objects with timezone."""
    print("=" * 70)
    print("Example 2: Python Datetime Objects with Timezone")
    print("=" * 70)

    # Create a timezone-aware datetime
    dt = datetime(2024, 3, 21, 9, 30, 0, tzinfo=INDIAN_STANDARD_TIME)
    print(f"\nDatetime object: {dt}")
    print(f"Timezone: {dt.tzinfo}")

    # Convert to ahargana
    ahargana = datetime_to_ahargana(dt)
    print(f"Ahargana: {ahargana:.6f}")

    # Calculate Panchanga elements for this specific time
    tithi = get_tithi(ahargana)
    nakshatra_num, nakshatra_name = get_nakshatra(ahargana)
    yoga_num, yoga_name = get_yoga(ahargana)
    karana_num, karana_name = get_karana(ahargana)

    print(f"\nPanchanga for {dt.strftime('%Y-%m-%d %H:%M %Z')}:")
    print(f"  Tithi: {tithi:.2f}")
    print(f"  Nakshatra: {nakshatra_num} - {nakshatra_name}")
    print(f"  Yoga: {yoga_num} - {yoga_name}")
    print(f"  Karana: {karana_num} - {karana_name}")
    print()


def example_3_lagna_with_specific_time():
    """Example 3: Calculate Lagna for specific time and location."""
    print("=" * 70)
    print("Example 3: Lagna (Ascendant) Calculation with Time-of-Day")
    print("=" * 70)

    # Get location
    mumbai = get_location_by_name("mumbai")
    print(f"\nLocation: {mumbai}")

    # Birth time: 2024-03-21 06:30 IST (sunrise time)
    dt_sunrise = datetime(2024, 3, 21, 6, 30, 0)
    ahargana_sunrise = datetime_to_ahargana(dt_sunrise, location=mumbai)

    # Birth time: 2024-03-21 14:30 IST (afternoon)
    dt_afternoon = datetime(2024, 3, 21, 14, 30, 0)
    ahargana_afternoon = datetime_to_ahargana(dt_afternoon, location=mumbai)

    # Birth time: 2024-03-21 22:30 IST (night)
    dt_night = datetime(2024, 3, 21, 22, 30, 0)
    ahargana_night = datetime_to_ahargana(dt_night, location=mumbai)

    # Calculate Lagna for each time
    lagna_sunrise = get_lagna(ahargana_sunrise, mumbai.latitude, mumbai.longitude)
    lagna_afternoon = get_lagna(ahargana_afternoon, mumbai.latitude, mumbai.longitude)
    lagna_night = get_lagna(ahargana_night, mumbai.latitude, mumbai.longitude)

    print("\nLagna changes throughout the day:")
    print(f"\n06:30 IST (Sunrise):")
    print(f"  {lagna_sunrise}")

    print(f"\n14:30 IST (Afternoon):")
    print(f"  {lagna_afternoon}")

    print(f"\n22:30 IST (Night):")
    print(f"  {lagna_night}")

    print("\nNote: The Lagna (rising sign) changes approximately every 2 hours")
    print("      as Earth rotates. This is now accurately calculated!")
    print()


def example_4_multiple_locations_same_time():
    """Example 4: Calculate Panchanga for different locations at same UTC time."""
    print("=" * 70)
    print("Example 4: Multiple Locations at Same UTC Time")
    print("=" * 70)

    # Same UTC moment for all locations
    utc_time = datetime(2024, 4, 15, 12, 0, 0)  # Noon UTC

    locations = ["mumbai", "delhi", "kolkata", "chennai"]

    print(f"\nCalculating Lagna for {utc_time} UTC across India:")
    print()

    for loc_name in locations:
        loc = get_location_by_name(loc_name)

        # Convert UTC time to ahargana (timezone_offset=0 for UTC)
        ahargana = datetime_to_ahargana(
            utc_time.replace(tzinfo=create_fixed_offset_timezone(0))
        )

        # Calculate Lagna
        lagna = get_lagna(ahargana, loc.latitude, loc.longitude)

        # Local time in IST (UTC+5:30)
        local_time = utc_time.replace(hour=utc_time.hour + 5, minute=30)

        print(f"{loc.name}:")
        print(f"  Local time: {local_time.strftime('%H:%M IST')}")
        print(f"  {lagna}")
        print()


def example_5_compare_times_on_same_day():
    """Example 5: Compare astronomical calculations at different times on same day."""
    print("=" * 70)
    print("Example 5: How Calculations Change Throughout the Day")
    print("=" * 70)

    delhi = get_location_by_name("delhi")
    date = (2024, 4, 15)

    print(f"\nLocation: {delhi}")
    print(f"Date: {date[0]}-{date[1]:02d}-{date[2]:02d}")
    print("\nTime-of-day variations:")
    print()

    # Calculate for different times of day
    times = [
        (0, 0, "Midnight"),
        (6, 0, "Sunrise"),
        (12, 0, "Noon"),
        (18, 0, "Sunset"),
    ]

    for hour, minute, label in times:
        ahargana = days_since_kali(
            gregorian_to_jdn(date[0], date[1], date[2], hour, minute, 0, 5.5)
        )

        tithi = get_tithi(ahargana)
        lagna = get_lagna(ahargana, delhi.latitude, delhi.longitude)

        print(f"{label} ({hour:02d}:{minute:02d} IST):")
        print(f"  Ahargana: {ahargana:.6f}")
        print(f"  Tithi: {tithi:.2f}")
        print(f"  Lagna: {lagna.rashi_name} {lagna.degree_in_rashi:.2f}°")
        print(f"  LST: {lagna.local_sidereal_time:.2f}h")
        print()

    print("Note: Tithi changes slowly (lunar day ~30 hours)")
    print("      Lagna changes rapidly (full cycle in ~24 hours)")
    print()


def example_6_backward_compatibility():
    """Example 6: Show that old code still works."""
    print("=" * 70)
    print("Example 6: Backward Compatibility")
    print("=" * 70)

    print("\nOld code (date only) still works without changes:")

    # This is how users used the library before
    jdn = gregorian_to_jdn(2024, 4, 15)  # No time parameters
    ahargana = days_since_kali(jdn)
    tithi = get_tithi(ahargana)

    print(f"  Date: 2024-04-15")
    print(f"  Tithi: {tithi:.2f}")
    print(f"  (Calculated at default noon UTC)")

    print("\nNew code can be more precise:")

    # New way with specific time
    jdn_new = gregorian_to_jdn(2024, 4, 15, 9, 30, 0, timezone_offset=5.5)
    ahargana_new = days_since_kali(jdn_new)
    tithi_new = get_tithi(ahargana_new)

    print(f"  Date/Time: 2024-04-15 09:30:00 IST")
    print(f"  Tithi: {tithi_new:.2f}")
    print(f"  (Calculated at exact time)")

    print("\nBoth methods work! Old code remains valid.")
    print()


def main():
    """Run all examples."""
    print("\n" + "=" * 70)
    print(" SURYA-SIDDHANTA TIMEZONE SUPPORT EXAMPLES")
    print("=" * 70)
    print()
    print("These examples demonstrate the new timezone-aware features that")
    print("make the Surya-Siddhanta library usable for modern time calculations.")
    print()

    example_1_basic_timezone_conversion()
    example_2_python_datetime_objects()
    example_3_lagna_with_specific_time()
    example_4_multiple_locations_same_time()
    example_5_compare_times_on_same_day()
    example_6_backward_compatibility()

    print("=" * 70)
    print(" For more information, see the documentation and tests.")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()
