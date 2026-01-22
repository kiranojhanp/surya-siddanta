"""
Tests for Location-Based Timezone Support
==========================================

Tests the timezone system using the locations.json database.
"""

import pytest
from datetime import datetime

from surya_siddhanta.time.timezones import (
    get_timezone_offset,
    get_timezone_name,
    get_timezone_offset_hours,
    INDIAN_STANDARD_TIME,
    NEPAL_TIME,
)
from surya_siddhanta.geography.location import (
    get_all_locations,
    get_location_by_name,
    list_available_locations,
)


class TestLocationDataLoading:
    """Test loading and parsing of locations.json"""

    def test_location_data_loads(self):
        """Test that location data loads successfully"""
        locations = get_all_locations()
        assert len(locations) > 0
        assert isinstance(locations, list)

    def test_location_structure(self):
        """Test that loaded locations have expected structure"""
        locations = get_all_locations()
        first_loc = locations[0]

        # Check required fields
        assert hasattr(first_loc, "name")
        assert hasattr(first_loc, "latitude")
        assert hasattr(first_loc, "longitude")
        assert hasattr(first_loc, "timezone_offset")
        assert hasattr(first_loc, "timezone_name")

        # Check field types
        assert isinstance(first_loc.name, str)
        assert isinstance(first_loc.latitude, (int, float))
        assert isinstance(first_loc.longitude, (int, float))


class TestLocationLookup:
    """Test location name lookup"""

    def test_lookup_mumbai(self):
        """Test lookup of Mumbai"""
        loc = get_location_by_name("Mumbai")
        assert loc is not None
        assert loc.timezone_offset == 5.5
        assert loc.timezone_name == "Asia/Kolkata"

    def test_lookup_kathmandu(self):
        """Test lookup of Kathmandu"""
        loc = get_location_by_name("Kathmandu")
        assert loc is not None
        assert loc.timezone_offset == 5.75
        assert loc.timezone_name == "Asia/Kathmandu"

    def test_lookup_ujjain(self):
        """Test lookup of Ujjain (reference location)"""
        loc = get_location_by_name("Ujjain")
        assert loc is not None
        assert loc.timezone_offset == 5.5
        assert loc.timezone_name == "Asia/Kolkata"

    def test_lookup_nonexistent_location(self):
        """Test that nonexistent location raises ValueError"""
        with pytest.raises(ValueError, match="Unknown location"):
            get_location_by_name("NonexistentCity")

    def test_case_insensitive_lookup(self):
        """Test that location lookup is case-insensitive"""
        loc_lower = get_location_by_name("mumbai")
        loc_upper = get_location_by_name("MUMBAI")
        loc_mixed = get_location_by_name("Mumbai")

        assert loc_lower.name == loc_upper.name == loc_mixed.name


class TestTimezoneOffset:
    """Test timezone offset retrieval"""

    def test_get_ist_offset(self):
        """Test getting IST offset"""
        offset = get_timezone_offset("Mumbai")
        assert offset == 5.5

    def test_get_nepal_offset(self):
        """Test getting Nepal offset"""
        offset = get_timezone_offset("Kathmandu")
        assert offset == 5.75

    def test_get_ujjain_offset(self):
        """Test getting Ujjain offset"""
        offset = get_timezone_offset("Ujjain")
        assert offset == 5.5

    def test_get_colombo_offset(self):
        """Test getting Colombo offset"""
        offset = get_timezone_offset("Colombo")
        assert offset == 5.5

    def test_invalid_location_raises(self):
        """Test that invalid location raises ValueError"""
        with pytest.raises(ValueError, match="Unknown location"):
            get_timezone_offset("Invalid/Location")


class TestTimezoneNames:
    """Test timezone name retrieval"""

    def test_get_ist_name(self):
        """Test getting IST timezone name"""
        tz_name = get_timezone_name("Mumbai")
        assert tz_name == "Asia/Kolkata"

    def test_get_nepal_name(self):
        """Test getting Nepal timezone name"""
        tz_name = get_timezone_name("Kathmandu")
        assert tz_name == "Asia/Kathmandu"

    def test_get_colombo_name(self):
        """Test getting Colombo timezone name"""
        tz_name = get_timezone_name("Colombo")
        assert tz_name == "Asia/Colombo"

    def test_invalid_location_raises(self):
        """Test that invalid location raises ValueError"""
        with pytest.raises(ValueError, match="Unknown location"):
            get_timezone_name("Invalid/Location")


class TestTimezoneOffsetWithDatetime:
    """Test get_timezone_offset_hours with datetime objects"""

    def test_ist_offset_with_datetime(self):
        """Test IST offset with datetime (no DST)"""
        dt = datetime(2024, 1, 15, 12, 0, 0)
        offset = get_timezone_offset_hours(dt, "Mumbai", use_dst=False)
        assert offset == 5.5

    def test_kathmandu_offset_with_datetime(self):
        """Test Kathmandu offset with datetime (no DST)"""
        dt = datetime(2024, 1, 15, 12, 0, 0)
        offset = get_timezone_offset_hours(dt, "Kathmandu", use_dst=False)
        assert offset == 5.75

    def test_fallback_to_json_offset(self):
        """Test that function falls back to JSON offset if DST calc not available"""
        dt = datetime(2024, 1, 15, 12, 0, 0)
        # This should work even without zoneinfo/pytz
        offset = get_timezone_offset_hours(dt, "Mumbai", use_dst=False)
        assert offset == 5.5

    def test_invalid_location_with_datetime_raises(self):
        """Test that invalid location raises ValueError"""
        dt = datetime(2024, 1, 15, 12, 0, 0)
        with pytest.raises(ValueError, match="Unknown location"):
            get_timezone_offset_hours(dt, "Invalid/Location")


class TestTimezoneConstants:
    """Test predefined timezone constants"""

    def test_indian_standard_time_constant(self):
        """Test INDIAN_STANDARD_TIME constant"""
        dt = datetime(2024, 1, 15, 14, 30, tzinfo=INDIAN_STANDARD_TIME)
        offset = dt.utcoffset()
        assert offset is not None
        assert offset.total_seconds() / 3600 == 5.5

    def test_nepal_time_constant(self):
        """Test NEPAL_TIME constant"""
        dt = datetime(2024, 1, 15, 14, 30, tzinfo=NEPAL_TIME)
        offset = dt.utcoffset()
        assert offset is not None
        assert offset.total_seconds() / 3600 == 5.75


class TestLocationDataIntegrity:
    """Test integrity and completeness of location data"""

    def test_all_locations_have_required_fields(self):
        """Test that all location entries have required fields"""
        locations = get_all_locations()

        for loc in locations:
            assert loc.name is not None and len(loc.name) > 0
            assert loc.latitude is not None
            assert loc.longitude is not None
            assert loc.timezone_offset is not None
            assert loc.timezone_name is not None

    def test_coordinates_in_valid_range(self):
        """Test that all coordinates are in valid range"""
        locations = get_all_locations()
        for loc in locations:
            # Valid latitude: -90 to +90
            assert -90 <= loc.latitude <= 90, (
                f"Invalid latitude {loc.latitude} in location {loc.name}"
            )
            # Valid longitude: -180 to +180
            assert -180 <= loc.longitude <= 180, (
                f"Invalid longitude {loc.longitude} in location {loc.name}"
            )

    def test_offsets_in_valid_range(self):
        """Test that all offsets are in valid range"""
        locations = get_all_locations()
        for loc in locations:
            offset = loc.timezone_offset
            if offset is not None:
                # Valid range: -12 to +14 hours
                assert -12 <= offset <= 14, (
                    f"Invalid offset {offset} in location {loc.name}"
                )

    def test_ujjain_exists(self):
        """Test that Ujjain (reference location) exists"""
        locations_list = list_available_locations()
        assert "ujjain" in locations_list


class TestCommonLocations:
    """Test that common locations are available"""

    def test_major_indian_cities(self):
        """Test that major Indian cities exist"""
        cities = ["mumbai", "delhi", "chennai", "bangalore", "kolkata"]
        for city in cities:
            loc = get_location_by_name(city)
            assert loc is not None
            assert loc.timezone_offset == 5.5
            assert loc.timezone_name == "Asia/Kolkata"

    def test_historical_cities(self):
        """Test that historical cities exist"""
        cities = ["varanasi", "mathura", "kurukshetra"]
        for city in cities:
            loc = get_location_by_name(city)
            assert loc is not None
            assert loc.timezone_name == "Asia/Kolkata"

    def test_nearby_countries(self):
        """Test that nearby country locations exist"""
        # Kathmandu (Nepal)
        kathmandu = get_location_by_name("kathmandu")
        assert kathmandu is not None
        assert kathmandu.timezone_name == "Asia/Kathmandu"

        # Colombo (Sri Lanka)
        colombo = get_location_by_name("colombo")
        assert colombo is not None
        assert colombo.timezone_name == "Asia/Colombo"


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
