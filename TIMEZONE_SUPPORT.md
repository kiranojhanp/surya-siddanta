# Timezone Support in Surya-Siddhanta

## Overview

The Surya-Siddhanta library now includes comprehensive timezone support, enabling accurate astronomical calculations for specific times and locations. This brings the ancient astronomical system into modern usage.

## What's New (v0.2.0)

### 1. Time-of-Day Precision

Previously, all calculations used **date-only** input (defaulting to noon UTC). Now you can specify:
- Hour, minute, and second
- Timezone offset (e.g., UTC+5:30 for IST)
- Automatic timezone conversion to UTC

### 2. Python DateTime Support

New `datetime_to_ahargana()` function accepts Python `datetime` objects with:
- Timezone-aware datetime objects
- IANA timezone names (e.g., "Asia/Kolkata")
- Location objects with timezone information

### 3. Enhanced Lagna Calculations

The Lagna (ascendant) calculation now uses the **actual time of day** from the ahargana's fractional part, providing accurate rising sign calculations for any moment.

### 4. Location Timezone Names

All predefined locations now include IANA timezone names for proper timezone handling with daylight saving time (DST) support where applicable.

## Quick Start

### Basic Usage with Time and Timezone

```python
from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali

# Old way: Date only (defaults to noon UTC)
jdn = gregorian_to_jdn(2024, 1, 15)

# New way: Date and time with timezone (IST = UTC+5:30)
jdn = gregorian_to_jdn(2024, 1, 15, 14, 30, 0, timezone_offset=5.5)
ahargana = days_since_kali(jdn)
```

### Using Python DateTime Objects

```python
from datetime import datetime
from surya_siddhanta.time.conversions import datetime_to_ahargana
from surya_siddhanta.time.timezones import INDIAN_STANDARD_TIME

# Create a timezone-aware datetime
dt = datetime(2024, 3, 21, 9, 30, 0, tzinfo=INDIAN_STANDARD_TIME)

# Convert to ahargana
ahargana = datetime_to_ahargana(dt)
```

### Using Location with Timezone

```python
from datetime import datetime
from surya_siddhanta.time.conversions import datetime_to_ahargana
from surya_siddhanta.geography.location import get_location_by_name

# Get location with timezone information
mumbai = get_location_by_name("mumbai")

# Naive datetime + location = timezone-aware calculation
dt = datetime(2024, 3, 21, 14, 30, 0)
ahargana = datetime_to_ahargana(dt, location=mumbai)
```

### Accurate Lagna Calculation

```python
from datetime import datetime
from surya_siddhanta.time.conversions import datetime_to_ahargana
from surya_siddhanta.geography.location import get_location_by_name
from surya_siddhanta.astrology.lagna import get_lagna

# Birth time: 2024-03-21 14:30 IST in Mumbai
dt = datetime(2024, 3, 21, 14, 30, 0)
mumbai = get_location_by_name("mumbai")

# Convert to ahargana with timezone
ahargana = datetime_to_ahargana(dt, location=mumbai)

# Calculate Lagna for this exact moment
lagna = get_lagna(ahargana, mumbai.latitude, mumbai.longitude)
print(lagna)  # Rising sign at this specific time
```

## API Reference

### Enhanced Functions

#### `gregorian_to_jdn(year, month, day, hour=12, minute=0, second=0, timezone_offset=0.0)`

Convert Gregorian date and time to Julian Day Number with timezone support.

**Parameters:**
- `year`: Year (negative for BCE)
- `month`: Month (1-12)
- `day`: Day (1-31)
- `hour`: Hour (0-23, default: 12)
- `minute`: Minute (0-59, default: 0)
- `second`: Second (0-59, default: 0)
- `timezone_offset`: Hours from UTC (e.g., 5.5 for IST, -5.0 for EST)

**Returns:** Julian Day Number in UTC

**Examples:**
```python
# Date only (backward compatible)
jdn = gregorian_to_jdn(2024, 1, 15)

# Date and time in UTC
jdn = gregorian_to_jdn(2024, 1, 15, 14, 30, 0)

# Date and time in IST (UTC+5:30)
jdn = gregorian_to_jdn(2024, 1, 15, 14, 30, 0, timezone_offset=5.5)
```

### New Functions

#### `datetime_to_ahargana(dt, timezone_name=None, location=None)`

Convert Python datetime to ahargana with automatic timezone handling.

**Parameters:**
- `dt`: Python datetime object (naive or timezone-aware)
- `timezone_name`: IANA timezone name (e.g., "Asia/Kolkata") for naive datetimes
- `location`: Location object with timezone info (alternative to timezone_name)

**Returns:** Ahargana (days since Kali Yuga epoch) with fractional precision

**Raises:** `ValueError` if `dt` is naive and neither `timezone_name` nor `location` is provided

**Examples:**
```python
from datetime import datetime
from surya_siddhanta.time.conversions import datetime_to_ahargana
from surya_siddhanta.time.timezones import INDIAN_STANDARD_TIME
from surya_siddhanta.geography.location import get_location_by_name

# Method 1: Timezone-aware datetime
dt = datetime(2024, 1, 15, 14, 30, 0, tzinfo=INDIAN_STANDARD_TIME)
ahargana = datetime_to_ahargana(dt)

# Method 2: Naive datetime + timezone name
dt = datetime(2024, 1, 15, 14, 30, 0)
ahargana = datetime_to_ahargana(dt, timezone_name="Asia/Kolkata")

# Method 3: Naive datetime + location
mumbai = get_location_by_name("mumbai")
ahargana = datetime_to_ahargana(dt, location=mumbai)
```

### Timezone Utilities

New module: `surya_siddhanta.time.timezones`

#### Predefined Timezones

```python
from surya_siddhanta.time.timezones import (
    INDIAN_STANDARD_TIME,      # UTC+5:30
    NEPAL_TIME,                # UTC+5:45
    CHINA_STANDARD_TIME,       # UTC+8:00
    JAPAN_STANDARD_TIME,       # UTC+9:00
)
```

#### Utility Functions

- `get_timezone_offset_hours(dt, tz_name)`: Get UTC offset for a timezone
- `localize_datetime(dt, tz_name)`: Make datetime timezone-aware
- `datetime_to_utc(dt, tz_name)`: Convert to UTC
- `create_fixed_offset_timezone(offset_hours)`: Create fixed-offset timezone

## Location Updates

All predefined locations now include `timezone_name`:

```python
from surya_siddhanta.geography.location import get_location_by_name

mumbai = get_location_by_name("mumbai")
print(mumbai.timezone_name)  # "Asia/Kolkata"
print(mumbai.timezone_offset)  # 5.5

kathmandu = get_location_by_name("kathmandu")
print(kathmandu.timezone_name)  # "Asia/Kathmandu"
print(kathmandu.timezone_offset)  # 5.75
```

## Backward Compatibility

**All existing code continues to work without changes!**

```python
# Old code still works
from surya_siddhanta import gregorian_to_jdn, days_since_kali, get_tithi

jdn = gregorian_to_jdn(2024, 1, 15)  # Defaults to noon UTC
ahargana = days_since_kali(jdn)
tithi = get_tithi(ahargana)
```

## Examples

See `examples/timezone_examples.py` for comprehensive examples including:
1. Basic timezone conversion
2. Python datetime objects with timezone
3. Lagna calculation with time-of-day
4. Multiple locations at same UTC time
5. Comparing calculations throughout the day
6. Backward compatibility demonstration

Run the examples:
```bash
python examples/timezone_examples.py
```

## Testing

Run the timezone tests:
```bash
pytest tests/test_timezones.py -v
```

## Requirements

### For Basic Timezone Support (Fixed Offsets)
No additional dependencies required. Uses Python's built-in `datetime.timezone`.

### For Full Timezone Support (IANA Timezones with DST)
- Python 3.9+ (includes `zoneinfo` module)
- OR install `pytz` for Python 3.8 and below:
  ```bash
  pip install pytz
  ```

## Migration Guide

### Updating Existing Code

If you want to add time precision to your existing code:

**Before:**
```python
jdn = gregorian_to_jdn(2024, 1, 15)
```

**After:**
```python
# Add specific time and timezone
jdn = gregorian_to_jdn(2024, 1, 15, 14, 30, 0, timezone_offset=5.5)
```

**Or use datetime objects:**
```python
from datetime import datetime
from surya_siddhanta import datetime_to_ahargana

dt = datetime(2024, 1, 15, 14, 30, 0)
ahargana = datetime_to_ahargana(dt, timezone_name="Asia/Kolkata")
```

## Important Notes

### Time Precision

- **Ahargana** now includes fractional days representing time-of-day
- **Lagna** calculations use the actual time from fractional ahargana
- **Tithi, Nakshatra, etc.** benefit from time precision (important near transition points)

### Timezone Handling

- All calculations internally use **UTC**
- Timezone offset is applied during **input conversion** only
- The `timezone_offset` in Location is for **display and conversion**, not for adjusting ahargana

### Longitude vs Timezone

- **Longitude correction** adjusts for solar time differences (4 min per degree)
- **Timezone offset** handles political/administrative time zones
- Both are applied appropriately in the conversion pipeline

## Troubleshooting

### Timezone not available error

If you get "Timezone support not available":
```bash
# For Python 3.9+, no action needed
# For Python 3.8 and below:
pip install pytz
```

### Naive datetime error

If you get "requires either timezone_name or location":
```python
# Option 1: Make datetime timezone-aware
from datetime import timezone
dt = dt.replace(tzinfo=timezone.utc)

# Option 2: Provide timezone_name
ahargana = datetime_to_ahargana(dt, timezone_name="Asia/Kolkata")

# Option 3: Provide location
ahargana = datetime_to_ahargana(dt, location=mumbai)
```

## Contributing

When adding new features related to time:
1. Ensure backward compatibility
2. Add tests to `tests/test_timezones.py`
3. Update examples in `examples/timezone_examples.py`
4. Document timezone behavior in docstrings

## Version History

### v0.2.0 (Current)
- Added timezone support
- Added time-of-day precision
- Added Python datetime integration
- Enhanced Lagna calculations
- Added IANA timezone names to locations
- Full backward compatibility maintained

### v0.1.0
- Initial release
- Date-only calculations
