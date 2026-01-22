import pytest
from surya_siddhanta.calendar.calendar import (
    get_tithi,
    get_nakshatra,
    get_yoga,
    get_karana,
    get_solar_month_sign,
    get_solar_month_name,
    get_paksha,
    is_adhimasa,
    get_ayananta,
    get_season,
    get_lunar_month_name,
    get_lunar_month_number,
    is_shukla_paksha,
    is_krishna_paksha,
    longitude_to_rashi,
    get_sun_rashi,
    get_moon_rashi,
    get_planet_rashi,
    get_all_planet_rashis,
)

# Ahargana for a known date, e.g., April 8, 2024
# This can be used for regression testing
AHARGANA_TEST = 1867100.0


def test_get_tithi():
    tithi = get_tithi(AHARGANA_TEST)
    assert tithi == pytest.approx(30.0, abs=1e-2)


def test_get_nakshatra():
    nakshatra_index, nakshatra_name = get_nakshatra(AHARGANA_TEST)
    assert 1.0 <= nakshatra_index <= 27.0
    assert isinstance(nakshatra_name, str)
    # Example assertion for a known value
    assert nakshatra_name == "Mula"


def test_get_yoga():
    yoga_index, yoga_name = get_yoga(AHARGANA_TEST)
    assert 1.0 <= yoga_index <= 27.0
    assert isinstance(yoga_name, str)
    # Example assertion for a known value
    assert yoga_name == "Vriddhi"


def test_get_karana():
    karana_index, karana_name = get_karana(AHARGANA_TEST)
    assert 1 <= karana_index <= 60
    assert isinstance(karana_name, str)
    # Example assertion for a known value
    assert karana_name == "Shakuni"


def test_get_solar_month_sign():
    solar_month = get_solar_month_sign(AHARGANA_TEST)
    assert 1 <= solar_month <= 12


def test_get_solar_month_name():
    month_name = get_solar_month_name(AHARGANA_TEST)
    assert isinstance(month_name, str)


def test_get_paksha():
    paksha = get_paksha(AHARGANA_TEST)
    assert paksha in ["Shukla Paksha (Waxing)", "Krishna Paksha (Waning)"]


def test_is_adhimasa():
    adhimasa = is_adhimasa(AHARGANA_TEST)
    assert isinstance(adhimasa, bool)


def test_get_ayananta():
    ayananta = get_ayananta(AHARGANA_TEST)
    assert ayananta in ["Uttarayana (Northward)", "Dakshinayana (Southward)"]


def test_get_season():
    season = get_season(AHARGANA_TEST)
    assert isinstance(season, str)


def test_get_lunar_month_name_amanta():
    month_name = get_lunar_month_name(AHARGANA_TEST, system="amanta")
    assert isinstance(month_name, str)
    assert month_name == "Margashirsha"


def test_get_lunar_month_name_purnimanta():
    month_name = get_lunar_month_name(AHARGANA_TEST, system="purnimanta")
    assert isinstance(month_name, str)
    assert month_name == "Margashirsha"


def test_get_lunar_month_number():
    month_num = get_lunar_month_number(AHARGANA_TEST)
    assert 1 <= month_num <= 12


def test_is_shukla_paksha():
    assert is_shukla_paksha(AHARGANA_TEST) == False


def test_is_krishna_paksha():
    assert is_krishna_paksha(AHARGANA_TEST) == True


def test_longitude_to_rashi():
    index, name = longitude_to_rashi(45.0)
    assert index == 2
    assert name == "Vrishabha (Taurus)"


def test_get_sun_rashi():
    index, name = get_sun_rashi(AHARGANA_TEST)
    assert 1 <= index <= 12
    assert isinstance(name, str)


def test_get_moon_rashi():
    index, name = get_moon_rashi(AHARGANA_TEST)
    assert 1 <= index <= 12
    assert isinstance(name, str)


def test_get_planet_rashi():
    index, name = get_planet_rashi(AHARGANA_TEST, "mars")
    assert 1 <= index <= 12
    assert isinstance(name, str)


def test_get_all_planet_rashis():
    rashis = get_all_planet_rashis(AHARGANA_TEST)
    assert isinstance(rashis, dict)
    assert "sun" in rashis
    assert "moon" in rashis
    assert "mars" in rashis
    assert "mercury" in rashis
    assert "jupiter" in rashis
    assert "venus" in rashis
    assert "saturn" in rashis
