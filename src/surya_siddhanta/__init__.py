"""
Surya-Siddhanta Library
=======================

A faithful implementation of the Surya-Siddhanta in Python.
"""

__version__ = "0.1.0"

from .time import days_since_kali, gregorian_to_jdn
from .sun import true_longitude_sun, mean_anomaly_sun
from .moon import true_longitude_moon, mean_anomaly_moon
from .planets import true_longitude_planet, is_retrograde
from .mean_motions import mean_longitude, Body
from .calendar import (
    get_tithi,
    get_nakshatra,
    get_yoga,
    get_karana,
    get_solar_month_sign,
    get_solar_month_name,
    get_paksha,
    is_adhimasa,
    is_kshaya,
    get_ayananta,
    get_season,
)
from .eclipses import (
    get_earth_shadow_diameter,
    get_apparent_diameter_moon,
    get_apparent_diameter_sun,
    get_eclipse_obsuration,
    get_eclipse_duration,
    get_eclipse_half_time,
    get_contact_time,
    is_total_eclipse,
    get_apparent_conjunction_solar,
    is_solar_eclipse_visible,
    get_eclipse_path_width,
    get_eclipse_magnitude,
)
from .geodesy import (
    get_declination,
    get_day_length,
    get_ascensional_difference,
    get_lagna,
    get_lagna_rising_time,
    get_gnomon_shadow_from_latitude,
    get_latitude_from_shadow_noon,
    get_shadow_length_from_altitude,
    get_altitude_from_shadow,
)
from .angles import (
    deg_to_decimal,
    decimal_to_dms,
    sign_longitude_to_deg,
    deg_to_sign_longitude,
)
from .anomalies import (
    get_manda_kendra,
    get_sighra_kendra,
    get_node_kendra,
)

__all__ = [
    "days_since_kali",
    "gregorian_to_jdn",
    "true_longitude_sun",
    "mean_anomaly_sun",
    "true_longitude_moon",
    "mean_anomaly_moon",
    "true_longitude_planet",
    "is_retrograde",
    "mean_longitude",
    "Body",
    "get_tithi",
    "get_nakshatra",
    "get_yoga",
    "get_karana",
    "get_solar_month_sign",
    "get_solar_month_name",
    "get_paksha",
    "is_adhimasa",
    "is_kshaya",
    "get_ayananta",
    "get_season",
    "get_earth_shadow_diameter",
    "get_apparent_diameter_moon",
    "get_apparent_diameter_sun",
    "get_eclipse_obsuration",
    "get_eclipse_duration",
    "get_eclipse_half_time",
    "get_contact_time",
    "is_total_eclipse",
    "get_apparent_conjunction_solar",
    "is_solar_eclipse_visible",
    "get_eclipse_path_width",
    "get_eclipse_magnitude",
    "get_declination",
    "get_day_length",
    "get_ascensional_difference",
    "get_lagna",
    "get_lagna_rising_time",
    "get_gnomon_shadow_from_latitude",
    "get_latitude_from_shadow_noon",
    "get_shadow_length_from_altitude",
    "get_altitude_from_shadow",
    "deg_to_decimal",
    "decimal_to_dms",
    "sign_longitude_to_deg",
    "deg_to_sign_longitude",
    "get_manda_kendra",
    "get_sighra_kendra",
    "get_node_kendra",
]
