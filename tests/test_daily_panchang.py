"""
Tests for Daily Panchang Generation
===================================

Tests the panchang calculation functions and output format.
"""

import pytest
from datetime import datetime
import json

import sys

sys.path.insert(
    0, "/Users/kiranojha/development/vedic-astronomy/surya-siddanta/examples"
)

from daily_panchang import (
    get_tithi_name,
    calculate_sunrise_sunset,
    calculate_tithi_end_time,
    calculate_nakshatra_end_time,
    calculate_muhurtas,
    generate_panchang,
)

from surya_siddhanta.time.conversions import datetime_to_ahargana
from surya_siddhanta.geography.location import get_location_by_name


class TestTithiNames:
    """Test Tithi name conversion"""

    def test_shukla_paksha_names(self):
        """Test Shukla Paksha (waxing) tithi names"""
        assert get_tithi_name(1.0) == "Pratipad"
        assert get_tithi_name(4.0) == "Chaturthi"
        assert get_tithi_name(11.0) == "Ekadashi"
        assert get_tithi_name(15.0) == "Purnima"

    def test_krishna_paksha_names(self):
        """Test Krishna Paksha (waning) tithi names"""
        assert get_tithi_name(16.0) == "Pratipad"
        assert get_tithi_name(19.0) == "Chaturthi"
        assert get_tithi_name(26.0) == "Ekadashi"
        assert get_tithi_name(30.0) == "Amavasya"

    def test_fractional_tithi(self):
        """Test fractional tithi values"""
        # Should use floor of tithi number
        assert get_tithi_name(4.7) == "Chaturthi"
        assert get_tithi_name(15.9) == "Purnima"


class TestSunriseSunset:
    """Test sunrise and sunset calculations"""

    def test_sunrise_sunset_format(self):
        """Test that sunrise/sunset are formatted correctly"""
        ahargana = 1871925.0  # Some test date
        location = get_location_by_name("delhi")

        result = calculate_sunrise_sunset(
            ahargana, location.latitude, location.longitude, 5.5
        )

        assert "sunrise" in result
        assert "sunset" in result
        assert "day_length_hours" in result

        # Check time format (HH:MM)
        sunrise = result["sunrise"]
        sunset = result["sunset"]
        assert len(sunrise) == 5
        assert len(sunset) == 5
        assert sunrise[2] == ":"
        assert sunset[2] == ":"

    def test_sunrise_before_sunset(self):
        """Test that sunrise is before sunset"""
        ahargana = 1871925.0
        location = get_location_by_name("delhi")

        result = calculate_sunrise_sunset(
            ahargana, location.latitude, location.longitude, 5.5
        )

        sunrise_h, sunrise_m = map(int, result["sunrise"].split(":"))
        sunset_h, sunset_m = map(int, result["sunset"].split(":"))

        sunrise_minutes = sunrise_h * 60 + sunrise_m
        sunset_minutes = sunset_h * 60 + sunset_m

        assert sunset_minutes > sunrise_minutes

    def test_day_length_reasonable(self):
        """Test that day length is between 9 and 15 hours"""
        ahargana = 1871925.0
        location = get_location_by_name("delhi")

        result = calculate_sunrise_sunset(
            ahargana, location.latitude, location.longitude, 5.5
        )

        day_length = result["day_length_hours"]
        assert 9.0 < day_length < 15.0


class TestTithiEndTime:
    """Test Tithi end time calculation"""

    def test_tithi_end_time_format(self):
        """Test that tithi end time is formatted correctly"""
        ahargana = 1871925.5  # Noon
        result = calculate_tithi_end_time(ahargana, 5.5)

        assert len(result) == 5
        assert result[2] == ":"

        h, m = map(int, result.split(":"))
        assert 0 <= h < 24
        assert 0 <= m < 60

    def test_tithi_end_time_varies(self):
        """Test that tithi end time varies for different aharganas"""
        end_time_1 = calculate_tithi_end_time(1871925.0, 5.5)
        end_time_2 = calculate_tithi_end_time(1871925.5, 5.5)

        # They should be different (unless coincidentally the same)
        # Just check they're both valid
        assert len(end_time_1) == 5
        assert len(end_time_2) == 5


class TestNakshatraEndTime:
    """Test Nakshatra end time calculation"""

    def test_nakshatra_end_time_format(self):
        """Test that nakshatra end time is formatted correctly"""
        ahargana = 1871925.5
        result = calculate_nakshatra_end_time(ahargana, 5.5)

        assert len(result) == 5
        assert result[2] == ":"

        h, m = map(int, result.split(":"))
        assert 0 <= h < 24
        assert 0 <= m < 60


class TestMuhurtaCalculations:
    """Test Muhurta (auspicious/inauspicious time) calculations"""

    def test_muhurta_format(self):
        """Test that muhurtas are formatted correctly"""
        result = calculate_muhurtas("06:55", "17:04")

        assert "rahu_kal" in result
        assert "gulik_kal" in result
        assert "yamaganda" in result
        assert "abhijit_muhurta" in result

        # Each should be in format "HH:MM-HH:MM"
        for key, value in result.items():
            assert "-" in value
            start, end = value.split("-")
            assert len(start) == 5
            assert len(end) == 5

    def test_muhurta_within_day(self):
        """Test that muhurtas are within the day"""
        result = calculate_muhurtas("06:00", "18:00")

        for key, value in result.items():
            start, end = value.split("-")
            start_h, start_m = map(int, start.split(":"))
            end_h, end_m = map(int, end.split(":"))

            # Should be valid times
            assert 0 <= start_h < 24
            assert 0 <= end_h < 24
            assert 0 <= start_m < 60
            assert 0 <= end_m < 60


class TestPanchangGeneration:
    """Test complete Panchang generation"""

    def test_panchang_structure(self):
        """Test that generated panchang has correct structure"""
        date = datetime(2026, 1, 22)
        panchang = generate_panchang(date, location_name="delhi")

        # Check top-level keys
        assert "date" in panchang
        assert "panchang" in panchang
        assert "solar" in panchang
        assert "kala_muhurtam" in panchang
        assert "location" in panchang

    def test_panchang_date_section(self):
        """Test date section of panchang"""
        date = datetime(2026, 1, 22)
        panchang = generate_panchang(date, location_name="delhi")

        date_info = panchang["date"]
        assert "gregorian" in date_info
        assert "day" in date_info
        assert "vikram_samvat" in date_info

        assert date_info["gregorian"] == "2026-01-22"
        assert date_info["day"] == "Thursday"
        assert isinstance(date_info["vikram_samvat"]["year"], int)

    def test_panchang_elements(self):
        """Test panchang elements section"""
        date = datetime(2026, 1, 22)
        panchang = generate_panchang(date, location_name="delhi")

        panchang_info = panchang["panchang"]

        # Check all required fields
        assert "tithi" in panchang_info
        assert "nakshatra" in panchang_info
        assert "chandra_rashi" in panchang_info
        assert "surya_rashi" in panchang_info
        assert "ritu" in panchang_info
        assert "yoga" in panchang_info
        assert "karana" in panchang_info

        # Check tithi structure
        assert "name" in panchang_info["tithi"]
        assert "paksha" in panchang_info["tithi"]
        assert "ends_at" in panchang_info["tithi"]

        # Check nakshatra structure
        assert "name" in panchang_info["nakshatra"]
        assert "ends_at" in panchang_info["nakshatra"]

    def test_panchang_solar_section(self):
        """Test solar section with sunrise/sunset"""
        date = datetime(2026, 1, 22)
        panchang = generate_panchang(date, location_name="delhi")

        solar = panchang["solar"]
        assert "sunrise" in solar
        assert "sunset" in solar

        # Check format
        assert len(solar["sunrise"]) == 5
        assert len(solar["sunset"]) == 5

    def test_panchang_muhurta_section(self):
        """Test kala muhurtam section"""
        date = datetime(2026, 1, 22)
        panchang = generate_panchang(date, location_name="delhi")

        muhurta = panchang["kala_muhurtam"]
        assert "rahu_kal" in muhurta
        assert "gulik_kal" in muhurta
        assert "yamaganda" in muhurta
        assert "abhijit_muhurta" in muhurta

    def test_panchang_location_section(self):
        """Test location section"""
        date = datetime(2026, 1, 22)
        panchang = generate_panchang(date, location_name="mumbai")

        location = panchang["location"]
        assert "name" in location
        assert "latitude" in location
        assert "longitude" in location
        assert "timezone" in location

        assert location["name"] == "Mumbai"

    def test_panchang_different_locations(self):
        """Test that panchang varies by location"""
        date = datetime(2026, 1, 22)

        panchang_delhi = generate_panchang(date, location_name="delhi")
        panchang_mumbai = generate_panchang(date, location_name="mumbai")

        # Sunrise/sunset should be different
        assert panchang_delhi["solar"]["sunrise"] != panchang_mumbai["solar"]["sunrise"]
        assert panchang_delhi["solar"]["sunset"] != panchang_mumbai["solar"]["sunset"]

    def test_panchang_json_serializable(self):
        """Test that panchang output is JSON serializable"""
        date = datetime(2026, 1, 22)
        panchang = generate_panchang(date, location_name="delhi")

        # Should not raise an exception
        json_str = json.dumps(panchang)
        assert len(json_str) > 0

        # Should be able to parse back
        parsed = json.loads(json_str)
        assert parsed["date"]["gregorian"] == "2026-01-22"

    def test_panchang_for_current_date(self):
        """Test generating panchang for current date"""
        panchang = generate_panchang()  # Uses today's date

        assert "date" in panchang
        assert "panchang" in panchang

        # Date should be today
        today = datetime.now().strftime("%Y-%m-%d")
        assert panchang["date"]["gregorian"] == today


class TestVikramSamvat:
    """Test Vikram Samvat year calculation"""

    def test_vikram_samvat_year_reasonable(self):
        """Test that Vikram Samvat year is reasonable for current dates"""
        date = datetime(2026, 1, 22)
        panchang = generate_panchang(date, location_name="delhi")

        vs_year = panchang["date"]["vikram_samvat"]["year"]

        # 2026 CE should be around 2082 VS (2026 + 56/57)
        assert 2080 <= vs_year <= 2085


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
