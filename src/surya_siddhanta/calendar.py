"""
Surya-Siddhanta Calendar
========================

Implements Panchanga elements: Tithi, Nakshatra, Yoga, Karana.
Chapter XIV.
"""

from typing import Tuple
from .sun import true_longitude_sun
from .moon import true_longitude_moon
from .utils import normalize_angle


def get_tithi(ahargana: float) -> float:
    """
    Calculate the Tithi (Lunar Day).
    Chapter XIV, Verse 12: 1 Tithi = 12 degrees separation between Moon and Sun.
    Returns value 1-30.
    1-15: Shukla Paksha (Waxing)
    16-30: Krishna Paksha (Waning)
    """
    l_sun = true_longitude_sun(ahargana)
    l_moon = true_longitude_moon(ahargana)

    diff = normalize_angle(l_moon - l_sun)
    tithi_index = diff / 12.0

    return tithi_index + 1.0  # 1-based index (e.g. 0-12 deg is Tithi 1)


def get_nakshatra(ahargana: float) -> float:
    """
    Calculate the Nakshatra (Lunar Mansion) of the Moon.
    Chapter XIV, Verse 15: 1 Nakshatra = 13 degrees 20 minutes (13.333 deg).
    Returns value 1-27.
    """
    l_moon = true_longitude_moon(ahargana)
    # 360 / 27 = 13.3333...
    nakshatra_span = 360.0 / 27.0

    index = l_moon / nakshatra_span
    return index + 1.0


def get_yoga(ahargana: float) -> float:
    """
    Calculate the Yoga.
    Sum of Sun and Moon Longitudes / 13 deg 20 min.
    """
    l_sun = true_longitude_sun(ahargana)
    l_moon = true_longitude_moon(ahargana)

    total = normalize_angle(l_sun + l_moon)
    yoga_span = 360.0 / 27.0

    index = total / yoga_span
    return index + 1.0


def get_karana(ahargana: float) -> Tuple[int, str]:
    """
    Calculate the Karana (half-tithi).
    Chapter XIV, Verse 67: Each lunar day is divided into two halves, called Karana.

    Returns (karana_index, karana_name).
    """
    l_sun = true_longitude_sun(ahargana)
    l_moon = true_longitude_moon(ahargana)

    # Karana is half-tithi: 6 degrees separation
    diff = normalize_angle(l_moon - l_sun)
    karana_index = int(diff / 6.0)

    # 11 fixed karanas (from Verse 67)
    # 1-4: Bava, Balava, Kaulava, Taitila
    # 5-7: Gara, Vanija, Vishti
    # 8-11: Bava, Balava, Kaulava, Taitila, Gara, Vanija
    # Repeats in cycle of 60

    fixed_karanas = [
        "Bava",
        "Balava",
        "Kaulava",
        "Taitila",
        "Gara",
        "Vanija",
        "Vishti",
        "Bava",
        "Balava",
        "Kaulava",
        "Taitila",
        "Gara",
        "Vanija",
    ]

    # 60 karanas in cycle
    karana_60 = karana_index % 60

    if karana_60 < 11:
        karana_name = fixed_karanas[karana_60]
        return karana_60 + 1, karana_name
    else:
        # Calculate movable karana (numbered 11-60)
        movable_karana = karana_60 + 1
        return movable_karana, f"movable {movable_karana}"


def get_solar_month_sign(ahargana: float) -> int:
    """
    Get the Solar Month (Rasi) of the Sun.
    1 (Aries/Mesha) to 12 (Pisces/Mina).
    """
    l_sun = true_longitude_sun(ahargana)
    return int(l_sun / 30.0) + 1


def get_solar_month_name(ahargana: float) -> str:
    """
    Get the name of solar month based on Sun's longitude.
    Chapter XIV, Verse 16: Month is named by asterism in which full moon occurs.

    Returns month name (Mesha, Vrishabha, etc.).
    """
    solar_month_idx = get_solar_month_sign(ahargana)

    # Solar month names (Chapter XIV)
    month_names = [
        "Mesha (Caitra)",
        "Vrishabha (Vaishakha)",
        "Mithuna (Jyeshtha)",
        "Karkataka (Ashadha)",
        "Simha (Shravana)",
        "Kanya (Bhadrapada)",
        "Tula (Ashvini)",
        "Vrishchika (Karttika)",
        "Dhanu (Margacirsha)",
        "Makara (Pausya)",
        "Kumbha (Magha)",
        "Meena (Phalguna)",
    ]

    idx = (solar_month_idx - 1) % 12
    return month_names[idx]


def get_paksha(ahargana: float) -> str:
    """
    Get the lunar Paksha (fortnight) - Shukla (waxing) or Krishna (waning).
    1-15: Shukla Paksha
    16-30: Krishna Paksha
    """
    tithi = get_tithi(ahargana)
    if tithi <= 15.0:
        return "Shukla Paksha (Waxing)"
    else:
        return "Krishna Paksha (Waning)"


def is_adhimasa(ahargana: float) -> bool:
    """
    Check if there is an Adhimasa (intercalary month) at given time.
    Chapter II, Verse 66: When two lunar months begin in same solar month, first is intercalary.

    Algorithm:
    1. Count lunar months (new moon to new moon) in current solar month
    2. If 2 lunar month starts occur in same solar month, first is Adhimasa

    Simplified: Check if next new moon occurs in same solar month as current new moon.
    """
    current_solar_month = get_solar_month_sign(ahargana)

    # Get approximate new moon (when Moon passes Sun)
    # New moon occurs when Moon longitude = Sun longitude (tithi = 30 or tithi = 1)
    # This requires finding when separation becomes 0 or 360 degrees

    # For simplified implementation, we approximate by checking solar month transitions
    # Find next solar month transition
    next_solar_month = get_solar_month_sign(
        ahargana + 30.0
    )  # Approx lunar month length

    # If more than one lunar month occurs in same solar month, it's Adhimasa
    # Simplified: Check if Sun stays in same sign for > 30 days (lunar month)

    # Get sun's solar month at current time and ~30 days later
    sun_long_now = true_longitude_sun(ahargana)
    sun_long_future = true_longitude_sun(ahargana + 29.53)  # Mean lunar month

    solar_month_now = int(sun_long_now / 30.0)
    solar_month_future = int(sun_long_future / 30.0)

    # If Sun hasn't changed solar month after a full lunar month, it could be Adhimasa
    # This is simplifed - full implementation requires exact new moon calculation
    if solar_month_now == solar_month_future:
        return True  # Possible Adhimasa

    return False


def is_kshaya(ahargana: float) -> bool:
    """
    Check if there is a Kshaya (omitted tithi).
    Chapter XIV context: When two tithis end in same solar day.

    Algorithm:
    1. Calculate tithi at sunrise of consecutive days
    2. If same tithi value appears twice (tithi < day count), it's Kshaya

    Simplified: Check if tithi duration < 1 day (24 hours)
    """
    # Get tithi at current time and 1 day later
    tithi_now = get_tithi(ahargana)
    tithi_next = get_tithi(ahargana + 1.0)

    # If tithi index skips a value, that's Kshaya
    # For example: If tithi goes from 7.9 to 9.1, tithi 8 is omitted

    # Simplified check: If tithi change > 1.0
    tithi_diff = (tithi_next - tithi_now) % 30.0

    # Normal change is ~1.0 tithi per day
    # If change is significantly different (> 1.5), indicates Kshaya
    if tithi_diff > 1.5 or tithi_diff < 0.5:
        return True

    return False


def get_ayananta(ahargana: float) -> str:
    """
    Get the Ayana (Solstical period) - Uttarayana or Dakshinayana.
    Chapter I, Verse 68:
    Uttarayana (northward motion): Sun enters Capricorn (10th sign, 270°)
    Dakshinayana (southward motion): Sun enters Cancer (4th sign, 90°)
    """
    from .sun import true_longitude_sun

    sun_long = true_longitude_sun(ahargana)

    if 270.0 <= sun_long < 360.0 or 0.0 <= sun_long < 90.0:
        return "Uttarayana (Northward)"
    else:
        return "Dakshinayana (Southward)"


def get_season(ahargana: float) -> str:
    """
    Get the Season (Ritu) - 6 seasons of 2 months each.
    Chapter I:
    Sisira (Cool): Jan-Feb
    Vasanta (Spring): Mar-Apr
    Grishma (Summer): May-Jun
    Varsha (Rains): Jul-Aug
    Sarad (Autumn): Sep-Oct
    Hemanta (Winter): Nov-Dec
    """
    from .sun import true_longitude_sun

    sun_long = true_longitude_sun(ahargana)

    # Each season is 2 months (60°)
    season_idx = int(sun_long / 60.0) % 6

    seasons = [
        "Sisira (Winter/Cool)",
        "Vasanta (Spring)",
        "Grishma (Summer)",
        "Varsha (Rains)",
        "Sarad (Autumn)",
        "Hemanta (Winter)",
    ]

    return seasons[season_idx]
