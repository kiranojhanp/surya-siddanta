"""
Surya-Siddhanta Calendar
========================

Implements Panchanga elements: Tithi, Nakshatra, Yoga, Karana.
[Ch. XIV] The five limbs (Panchangas) of the Vedic calendar system.
"""

from typing import Tuple
from ..celestial.sun import true_longitude_sun
from ..celestial.moon import true_longitude_moon
from ..core.utils import normalize_angle


def get_tithi(ahargana: float) -> float:
    """
    Calculate the Tithi (Lunar Day).

    [Ch. XIV, v.12] A Tithi is defined as 12° of angular separation between
    the Moon and Sun. There are 30 Tithis in a lunar month.

    Formula: Tithi = (Moon longitude - Sun longitude) / 12°

    Tithi classification:
    - 1-15: Shukla Paksha (Waxing Moon)
    - 16-30: Krishna Paksha (Waning Moon)
    - Tithi 15: Purnima (Full Moon)
    - Tithi 30/1: Amavasya (New Moon)

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Tithi value (1-30)
    """
    l_sun = true_longitude_sun(ahargana)
    l_moon = true_longitude_moon(ahargana)

    # [Ch. XIV, v.12] Calculate angular separation
    diff = normalize_angle(l_moon - l_sun)
    tithi_index = diff / 12.0

    return tithi_index + 1.0  # 1-based index (e.g. 0-12° is Tithi 1)


def get_nakshatra(ahargana: float) -> float:
    """
    Calculate the Nakshatra (Lunar Mansion) of the Moon.

    [Ch. XIV, v.15] The ecliptic is divided into 27 Nakshatras,
    each spanning 13° 20' (13.333°). The Moon's Nakshatra indicates
    which lunar mansion it occupies.

    Formula: Nakshatra = Moon longitude / 13.333°

    The 27 Nakshatras represent the Moon's daily motion through fixed
    star groups, completing one cycle in approximately 27.3 days.

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Nakshatra value (1-27)
    """
    l_moon = true_longitude_moon(ahargana)

    # [Ch. XIV, v.15] Each Nakshatra spans 360° / 27 = 13.333°
    nakshatra_span = 360.0 / 27.0

    index = l_moon / nakshatra_span
    return index + 1.0


def get_yoga(ahargana: float) -> float:
    """
    Calculate the Yoga.

    [Ch. XIV] Yoga is calculated from the sum of Sun and Moon longitudes,
    divided into 27 divisions like Nakshatras.

    Formula: Yoga = (Sun longitude + Moon longitude) / 13.333°

    The 27 Yogas represent auspicious and inauspicious combinations
    of the Sun and Moon positions.

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Yoga value (1-27)
    """
    l_sun = true_longitude_sun(ahargana)
    l_moon = true_longitude_moon(ahargana)

    # [Ch. XIV] Sum of solar and lunar longitudes
    total = normalize_angle(l_sun + l_moon)
    yoga_span = 360.0 / 27.0

    index = total / yoga_span
    return index + 1.0


def get_karana(ahargana: float) -> Tuple[int, str]:
    """
    Calculate the Karana (half-tithi).

    [Ch. XIV, v.67] Each Tithi (lunar day) is divided into two halves called
    Karana. Each Karana spans 6° of separation between Moon and Sun.

    Formula: Karana = (Moon longitude - Sun longitude) / 6°

    There are 11 Karanas that repeat cyclically:
    - 7 movable (Chara): Bava, Balava, Kaulava, Taitila, Gara, Vanija, Vishti
    - 4 fixed (Sthira): Shakuni, Chatushpada, Naga, Kimstughna

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Tuple of (karana_index, karana_name)
    """
    l_sun = true_longitude_sun(ahargana)
    l_moon = true_longitude_moon(ahargana)

    # [Ch. XIV, v.67] Karana is half-tithi: 6° of separation
    diff = normalize_angle(l_moon - l_sun)
    karana_index = int(diff / 6.0)

    # [Ch. XIV, v.67] The 11 Karanas repeat in a cycle of 60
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

    # 60 Karanas in one lunar month cycle
    karana_60 = karana_index % 60

    if karana_60 < 11:
        karana_name = fixed_karanas[karana_60]
        return karana_60 + 1, karana_name
    else:
        # Movable Karanas (numbered 11-60)
        movable_karana = karana_60 + 1
        return movable_karana, f"movable {movable_karana}"


def get_solar_month_sign(ahargana: float) -> int:
    """
    Get the Solar Month (Rasi) based on Sun's position.

    [Ch. XIV, v.16] The solar month is determined by which zodiac sign
    (30° division) the Sun occupies. Returns 1-12 corresponding to:
    1=Aries, 2=Taurus, ..., 12=Pisces.

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Solar month number (1-12)
    """
    l_sun = true_longitude_sun(ahargana)
    return int(l_sun / 30.0) + 1


def get_solar_month_name(ahargana: float) -> str:
    """
    Get the name of the solar month.

    [Ch. XIV, v.16] Each solar month is named according to the Nakshatra
    where the full moon occurs. The month begins when the Sun enters
    a new zodiac sign.

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Solar month name with lunar equivalent
    """
    solar_month_idx = get_solar_month_sign(ahargana)

    # [Ch. XIV, v.16] Solar month names with lunar month equivalents
    month_names = [
        "Mesha (Caitra)",  # Aries (Mar-Apr)
        "Vrishabha (Vaishakha)",  # Taurus (Apr-May)
        "Mithuna (Jyeshtha)",  # Gemini (May-Jun)
        "Karkataka (Ashadha)",  # Cancer (Jun-Jul)
        "Simha (Shravana)",  # Leo (Jul-Aug)
        "Kanya (Bhadrapada)",  # Virgo (Aug-Sep)
        "Tula (Ashvini)",  # Libra (Sep-Oct)
        "Vrishchika (Karttika)",  # Scorpio (Oct-Nov)
        "Dhanu (Margacirsha)",  # Sagittarius (Nov-Dec)
        "Makara (Pausya)",  # Capricorn (Dec-Jan)
        "Kumbha (Magha)",  # Aquarius (Jan-Feb)
        "Meena (Phalguna)",  # Pisces (Feb-Mar)
    ]

    idx = (solar_month_idx - 1) % 12
    return month_names[idx]


def get_paksha(ahargana: float) -> str:
    """
    Get the lunar Paksha (fortnight).

    [Ch. XIV] The lunar month is divided into two Pakshas:
    - Shukla Paksha (Waxing, Tithis 1-15): Moon growing from New to Full
    - Krishna Paksha (Waning, Tithis 16-30): Moon shrinking from Full to New

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Paksha name
    """
    tithi = get_tithi(ahargana)
    if tithi <= 15.0:
        return "Shukla Paksha (Waxing)"
    else:
        return "Krishna Paksha (Waning)"


def is_adhimasa(ahargana: float) -> bool:
    """
    Check if there is an Adhimasa (intercalary month).

    [Ch. II, v.66] When two lunar months (new moon to new moon) occur
    within the same solar month, the first lunar month is considered
    intercalary (Adhimasa). This synchronizes the lunar and solar calendars.

    Adhimasa occurs approximately every 2.7 years (32-33 months).

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        True if current time is in an Adhimasa period
    """
    current_solar_month = get_solar_month_sign(ahargana)

    # Check if Sun remains in same sign after one mean lunar month (29.53 days)
    sun_long_now = true_longitude_sun(ahargana)
    sun_long_future = true_longitude_sun(ahargana + 29.53)

    solar_month_now = int(sun_long_now / 30.0)
    solar_month_future = int(sun_long_future / 30.0)

    # [Ch. II, v.66] If Sun hasn't changed solar month after a full lunar
    # month, it indicates two new moons in one solar month (Adhimasa)
    if solar_month_now == solar_month_future:
        return True

    return False


def get_ayananta(ahargana: float) -> str:
    """
    Get the Ayana (Solsticial period).

    [Ch. I, v.68] The year is divided into two Ayanas based on the
    Sun's apparent northward or southward motion:

    - Uttarayana (Northward): Sun enters Capricorn (270°) to Cancer (90°)
      Winter solstice to Summer solstice (Dec-Jun)
    - Dakshinayana (Southward): Sun enters Cancer (90°) to Capricorn (270°)
      Summer solstice to Winter solstice (Jun-Dec)

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Ayana name
    """
    sun_long = true_longitude_sun(ahargana)

    # [Ch. I, v.68] Uttarayana: 270° (Capricorn) to 90° (Cancer)
    if 270.0 <= sun_long < 360.0 or 0.0 <= sun_long < 90.0:
        return "Uttarayana (Northward)"
    else:
        return "Dakshinayana (Southward)"


def get_season(ahargana: float) -> str:
    """
    Get the Season (Ritu).

    [Ch. I] The year is divided into six seasons of two solar months each:

    1. Sisira (Cool/Pre-spring): Aquarius-Pisces (Jan-Mar)
    2. Vasanta (Spring): Aries-Taurus (Mar-May)
    3. Grishma (Summer): Gemini-Cancer (May-Jul)
    4. Varsha (Rains/Monsoon): Leo-Virgo (Jul-Sep)
    5. Sarad (Autumn): Libra-Scorpio (Sep-Nov)
    6. Hemanta (Winter): Sagittarius-Capricorn (Nov-Jan)

    Args:
        ahargana: Days since Kali Yuga epoch

    Returns:
        Season name
    """
    sun_long = true_longitude_sun(ahargana)

    # [Ch. I] Each season spans 60° (2 solar months)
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
