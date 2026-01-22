#!/usr/bin/env python3
"""
Complete Panchanga Example
===========================

This example demonstrates all the features of the surya-siddhanta library,
including the newly integrated features from "The Calendars of India":

1. Era systems (Kali Yuga, Vikram Samvat, Shalivahana Shaka)
2. Amanta vs Purnimanta lunar month systems
3. Planetary Rashi positions
4. Geographic location adjustments
5. Lunar periodicities
6. Lagna (Ascendant) calculations
7. Complete Panchanga elements

Usage:
    python examples/complete_panchanga.py
"""

import sys
from datetime import datetime

# Add src to path for imports
sys.path.insert(0, "src")

from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali
from surya_siddhanta.time.eras import (
    get_all_era_years,
    format_date_in_era,
    get_era_info,
    gregorian_year_to_kali_approximate,
)
from surya_siddhanta.calendar.calendar import (
    get_tithi,
    get_nakshatra,
    get_yoga,
    get_karana,
    get_solar_month_name,
    get_paksha,
    is_adhimasa,
    get_ayananta,
    get_season,
    get_lunar_month_name,
    get_lunar_month_number,
    is_shukla_paksha,
    is_krishna_paksha,
    get_all_planet_rashis,
    format_planetary_positions,
    get_sun_rashi,
    get_moon_rashi,
)
from surya_siddhanta.geography.location import (
    get_location_by_name,
    UJJAIN,
    get_location_offset_info,
    adjust_ahargana_for_location,
    list_available_locations,
)
from surya_siddhanta.astrology.lagna import get_lagna, format_lagna_info
from surya_siddhanta.time.conversions import (
    get_all_lunar_periodicities,
    is_eclipse_season,
    get_saros_cycle_info,
)


def print_header(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def generate_complete_panchanga(
    year: int,
    month: int,
    day: int,
    location_name: str = "ujjain",
    lunar_system: str = "amanta",
):
    """
    Generate a complete traditional Panchanga for a given date and location.

    Args:
        year: Gregorian year
        month: Month (1-12)
        day: Day of month
        location_name: Name of location (see list_available_locations())
        lunar_system: "amanta" or "purnimanta"
    """

    print_header("COMPLETE PANCHANGA - Surya Siddhanta Calculations")
    print(f"Date: {month}/{day}/{year} (Gregorian)")
    print(f"Lunar System: {lunar_system.capitalize()}")

    # Get location
    try:
        location = get_location_by_name(location_name)
        print(f"Location: {location}")
    except ValueError:
        print(f"Unknown location '{location_name}', using Ujjain (reference)")
        location = UJJAIN

    # Convert to Ahargana
    jdn = gregorian_to_jdn(year, month, day)
    ahargana_ujjain = days_since_kali(jdn)

    # Adjust for location
    ahargana = adjust_ahargana_for_location(ahargana_ujjain, location)

    # Show location offset info if not Ujjain
    if location != UJJAIN:
        offset_info = get_location_offset_info(location)
        print(
            f"Time offset from Ujjain: {offset_info['offset_minutes']:.1f} minutes {offset_info['timing']}"
        )

    # ========================================================================
    # ERA SYSTEMS
    # ========================================================================
    print_header("1. ERA SYSTEMS")

    era_years = get_all_era_years(ahargana)
    print(f"Kali Yuga Year:        {era_years['kali_yuga']}")
    print(f"Vikram Samvat:         {era_years['vikram_samvat']}")
    print(f"Shalivahana Shaka:     {era_years['shalivahana_shaka']}")

    print(f"\nFormatted: {format_date_in_era(ahargana, 'vikram_samvat')}")

    # ========================================================================
    # PANCHANGA - FIVE LIMBS
    # ========================================================================
    print_header("2. PANCHANGA (Five Limbs)")

    tithi = get_tithi(ahargana)
    nakshatra_idx, nakshatra_name = get_nakshatra(ahargana)
    yoga_idx, yoga_name = get_yoga(ahargana)
    karana_idx, karana_name = get_karana(ahargana)
    paksha = get_paksha(ahargana)

    print(f"Tithi:      {tithi:.2f} ({paksha})")
    print(f"Nakshatra:  {nakshatra_idx} - {nakshatra_name}")
    print(f"Yoga:       {yoga_idx} - {yoga_name}")
    print(f"Karana:     {karana_idx} - {karana_name}")

    # ========================================================================
    # LUNAR MONTH (Regional Systems)
    # ========================================================================
    print_header("3. LUNAR MONTH")

    lunar_month_name = get_lunar_month_name(ahargana, lunar_system)
    lunar_month_num = get_lunar_month_number(ahargana, lunar_system)

    print(f"Lunar Month ({lunar_system}): {lunar_month_name} (Month {lunar_month_num})")
    print(f"Shukla Paksha (waxing): {is_shukla_paksha(ahargana)}")
    print(f"Krishna Paksha (waning): {is_krishna_paksha(ahargana)}")

    # Show both systems for comparison
    if lunar_system == "amanta":
        purnimanta_month = get_lunar_month_name(ahargana, "purnimanta")
        print(f"\nFor comparison, Purnimanta system: {purnimanta_month}")
    else:
        amanta_month = get_lunar_month_name(ahargana, "amanta")
        print(f"\nFor comparison, Amanta system: {amanta_month}")

    # ========================================================================
    # SOLAR MONTH & SEASONS
    # ========================================================================
    print_header("4. SOLAR MONTH & SEASONS")

    solar_month = get_solar_month_name(ahargana)
    season = get_season(ahargana)
    ayananta = get_ayananta(ahargana)
    adhimasa = is_adhimasa(ahargana)

    print(f"Solar Month:    {solar_month}")
    print(f"Season (Ritu):  {season}")
    print(f"Ayananta:       {ayananta}")
    print(f"Adhimasa (Intercalary Month): {adhimasa}")

    # ========================================================================
    # PLANETARY POSITIONS (RASHIS)
    # ========================================================================
    print_header("5. PLANETARY POSITIONS (Rashi)")

    print(format_planetary_positions(ahargana))

    # ========================================================================
    # LAGNA (ASCENDANT)
    # ========================================================================
    print_header("6. LAGNA (Ascendant)")

    try:
        lagna_info = get_lagna(ahargana, location.latitude, location.longitude)
        print(format_lagna_info(lagna_info))
    except Exception as e:
        print(f"Error calculating Lagna: {e}")
        print("(Lagna calculation requires valid geographic coordinates)")

    # ========================================================================
    # LUNAR PERIODICITIES
    # ========================================================================
    print_header("7. LUNAR PERIODICITIES")

    lunar_cycles = get_all_lunar_periodicities(ahargana)

    print(f"Synodic (Phase):      {lunar_cycles['synodic'] * 100:.1f}%")
    print(f"Sidereal (Orbit):     {lunar_cycles['sidereal'] * 100:.1f}%")
    print(f"Anomalistic (Distance): {lunar_cycles['anomalistic'] * 100:.1f}%")
    print(f"Draconic (Node):      {lunar_cycles['draconic'] * 100:.1f}%")

    print(f"\nEclipse Season: {lunar_cycles['eclipse_season']}")
    if lunar_cycles["eclipse_season"]:
        print("  ⚠ Eclipses are possible during this period!")

    # Saros cycle info
    saros = lunar_cycles["saros_info"]
    print(f"\nSaros Cycle #{saros['saros_number']}")
    print(f"  Progress: {saros['fraction_complete'] * 100:.1f}%")
    print(f"  Days into cycle: {saros['days_into_cycle']:.1f}")
    print(f"  Years into cycle: {saros['years_into_cycle']:.2f}")

    # ========================================================================
    # SUMMARY
    # ========================================================================
    print_header("SUMMARY")

    print(f"This Panchanga shows the complete traditional Hindu calendar")
    print(
        f"elements for {lunar_month_name} {tithi:.0f}, {format_date_in_era(ahargana, 'vikram_samvat')}"
    )
    print(f"calculated using the Surya Siddhanta astronomical system.")
    print(f"\nNakshatra: {nakshatra_name} | Yoga: {yoga_name}")

    sun_rashi = get_sun_rashi(ahargana)
    moon_rashi = get_moon_rashi(ahargana)
    print(f"Sun in {sun_rashi[1]} | Moon in {moon_rashi[1]}")

    if location != UJJAIN:
        print(f"\nCalculations adjusted for {location.name}")
        print(f"(Base calculations are for Ujjain as per Surya Siddhanta)")

    print("\n" + "=" * 70)


def demonstrate_era_conversions():
    """Demonstrate era system conversions."""
    print_header("ERA SYSTEM CONVERSIONS")

    # Show conversion for year 2024
    year = 2024
    print(f"Gregorian Year: {year}")

    kali_year = gregorian_year_to_kali_approximate(year)
    print(f"  → Kali Yuga: {kali_year}")

    from surya_siddhanta.time.eras import kali_to_vikram_samvat, kali_to_shalivahana_shaka

    vikram = kali_to_vikram_samvat(kali_year)
    shaka = kali_to_shalivahana_shaka(kali_year)

    print(f"  → Vikram Samvat: {vikram}")
    print(f"  → Shalivahana Shaka: {shaka}")

    # Show era information
    print("\nEra Information:")
    for era_name in ["kali", "vikram_samvat", "shalivahana_shaka"]:
        info = get_era_info(era_name)
        print(f"\n{info['name']}:")
        print(f"  Epoch: {info['epoch_date']}")
        print(f"  Region: {info['region']}")
        print(f"  Usage: {info['usage']}")


def demonstrate_location_adjustments():
    """Demonstrate geographic location adjustments."""
    print_header("GEOGRAPHIC LOCATION ADJUSTMENTS")

    # Use April 15, 2024 as example
    jdn = gregorian_to_jdn(2024, 4, 15)
    ahargana_ujjain = days_since_kali(jdn)

    print("Tithi calculations for different locations:")
    print("(Same moment in time, different local sunrise times)")
    print()

    cities = ["ujjain", "delhi", "mumbai", "kolkata", "chennai"]

    for city_name in cities:
        location = get_location_by_name(city_name)
        ahargana_local = adjust_ahargana_for_location(ahargana_ujjain, location)
        tithi = get_tithi(ahargana_local)

        offset_info = get_location_offset_info(location)
        print(
            f"{location.name:15} Tithi: {tithi:5.2f}  "
            f"(offset: {offset_info['offset_minutes']:+6.1f} min)"
        )


def show_available_locations():
    """Show all available predefined locations."""
    print_header("AVAILABLE LOCATIONS")

    locations = list_available_locations()
    print(f"Total locations: {len(locations)}\n")

    for i, loc_name in enumerate(locations, 1):
        location = get_location_by_name(loc_name)
        print(f"{i:2}. {location}")


def main():
    """Main demonstration function."""

    # Show current date Panchanga
    today = datetime.now()
    generate_complete_panchanga(
        today.year,
        today.month,
        today.day,
        location_name="delhi",  # Change to your location
        lunar_system="amanta",  # or "purnimanta"
    )

    # Additional demonstrations
    print("\n\n")
    demonstrate_era_conversions()

    print("\n\n")
    demonstrate_location_adjustments()

    print("\n\n")
    show_available_locations()

    # Example for a specific date
    print("\n\n")
    print_header("EXAMPLE: Historical Date")
    print("Calculating Panchanga for June 6, 2024 (known new moon)")
    generate_complete_panchanga(2024, 6, 6, "varanasi", "purnimanta")

    print("\n\n" + "=" * 70)
    print("Example completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
