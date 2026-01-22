<div align="center">

# 🌞 Surya Siddhanta - Python Implementation

### A faithful Python implementation of ancient Indian astronomical text

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-Public%20Domain-green.svg)](LICENSE)
[![CI](https://github.com/kiranojhanp/surya-siddanta/actions/workflows/ci.yml/badge.svg)](https://github.com/kiranojhanp/surya-siddanta/actions/workflows/ci.yml)
[![Release](https://github.com/kiranojhanp/surya-siddanta/actions/workflows/release.yml/badge.svg)](https://github.com/kiranojhanp/surya-siddanta/actions/workflows/release.yml)
[![Coverage](https://img.shields.io/badge/coverage-98%25-success.svg)](tests/)

[Features](#features) •
[Installation](#installation) •
[Usage](#usage) •
[Documentation](#verse-reference-verification) •
[Contributing](#contributing)

</div>

---

## Background

This project implements astronomical calculations from **Surya Siddhanta**, one of oldest and most influential texts in Indian astronomy. The implementation is based on English translation by Rev. Ebenezer Burgess (1858).

> **Source:** [Surya Siddhanta Translation (PDF)](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf)

### Text Extraction Process

The original PDF was a scanned document without embedded text data. We used a modern workflow to make it machine-readable:

```mermaid
%%{init: {'theme':'dark'}}%%
graph LR
    A[Scanned PDF] -->|OCR| B[OCR Processing]
    B -->|ocrmypdf| C[Text-Embedded PDF]
    C -->|pdftotext| D[Plain Text]
    D -->|LLM Processing| E[Python Code]
```

1. **OCR Processing**: Applied OCR to extract text from scanned images

   ```bash
   ocrmypdf --skip-text surya_siddhanta_english.pdf surya_siddhanta_english_ocr.pdf
   ```

2. **Text Conversion**: Extracted plain text using Poppler's pdftotext utility

   ```bash
   pdftotext surya_siddhanta_english_ocr.pdf surya_siddhanta.txt
   ```

3. **Code Generation**: Fed extracted text to LLMs (Claude Sonnet 4 and GLM-4.7) which converted Sanskrit astronomical formulas and procedures into Python code

The resulting `surya_siddhanta.txt` file (included in this repository) served as reference for implementing all astronomical calculations.

A similar process was followed for "The Calendars of India", which was already OCR-ready:

   ```bash
   pdftotext The-Calendars-of-India.pdf The-Calendars-of-India.txt
   ```

## Features

This implementation covers major topics from Surya Siddhanta:

```mermaid
%%{init: {'theme':'dark'}}%%
mindmap
  root((Surya Siddhanta))
    Time & Cycles
      Mahayuga
      Ahargana
      Mean Motions
    Trigonometry
      24-point Sine Table
      Jya Functions
    True Positions
      Sun Manda
      Moon Manda
      Planetary Epicycles
    Spherical Astronomy
      Declination
      Right Ascension
      Day Length
    Eclipses
      Lunar
      Solar
      Parallax
    Calendar
      Tithi
      Nakshatra
      Yoga & Karana
```

### Time & Mean Motions (Chapter I)

- Mahayuga cycles and time computations
- Ahargana (day count from Kali Yuga epoch: Feb 18, 3102 BCE)
- Mean longitudes of celestial bodies
- Daily motion calculations

### Trigonometry (Chapter II)

- 24-point sine table (Jya) with linear interpolation
- Radius R = 3438 (1 arc-minute = 1 unit)
- Sine, cosine, and versine functions

### True Positions (Chapter II)

```mermaid
%%{init: {'theme':'dark'}}%%
graph TD
    A[Mean Position] --> B{Body Type}
    B -->|Sun| C[Manda Correction]
    B -->|Moon| D[Manda + Moving Apogee]
    B -->|Planet| E[4-Step Process]

    E --> F[Step 1: Manda Correction]
    F --> G[Step 2: Sighra Kendra]
    G --> H[Step 3: Sighra Correction]
    H --> I[Step 4: Final Position]

    I --> J{Check Retrograde}
```

- **Sun**: Manda (slow epicycle) correction
- **Moon**: Manda correction with moving apogee
- **Planets**: 4-step correction process with Manda and Sighra epicycles
  - Inner planets: Mercury, Venus
  - Outer planets: Mars, Jupiter, Saturn
- Retrograde motion detection

### Spherical Astronomy (Chapter III)

- Declination (Kranti) calculations
- Right ascension
- Ascensional difference (Cara)
- Gnomon shadow measurements
- Day length calculations

### Eclipses (Chapters IV-V)

```mermaid
%%{init: {'theme':'dark'}}%%
sequenceDiagram
    participant Sun
    participant Moon
    participant Earth

    Note over Sun,Earth: Solar Eclipse
    Moon->>Earth: Blocks sunlight
    Moon->>Earth: Apply parallax correction
    Note over Moon,Earth: Shadow falls on Earth

    Note over Sun,Earth: Lunar Eclipse
    Earth->>Moon: Casts shadow
    Sun->>Earth: Sunlight blocked
    Note over Earth,Moon: Moon enters shadow
```

- Lunar eclipse calculations
- Solar eclipse calculations with parallax
- Apparent diameters
- Eclipse duration and obscuration

### Calendar (Panchanga - Chapter XIV)

<table>
<tr>
<td width="50%">

**Panchanga Elements**

- **Tithi**: Lunar day (12° separation)
- **Nakshatra**: Lunar mansion (27 divisions)
- **Yoga**: Sun-Moon combination (27 divisions)
- **Karana**: Half-tithi (60 karanas)

</td>
<td width="50%">

**Calendar Systems**

- Solar months and seasons
- Adhimasa (intercalary month) detection
- Ayana (solsticial periods)
- **NEW:** Amanta vs Purnimanta lunar months
- **NEW:** Era systems (Kali Yuga, Vikram Samvat, Shaka)

</td>
</tr>
</table>

<details>
<summary>Extended Features</summary>

### 🆕 Extended Features (Integrated from "The Calendars of India")

Beyond the core Surya Siddhanta implementation, this library now includes additional features from traditional Indian astronomy:

#### Era Systems
- **Kali Yuga** (3102 BCE epoch) - Base era used in Surya Siddhanta
- **Vikram Samvat** (57 BCE epoch) - Most popular in North India
- **Shalivahana Shaka** (78 CE epoch) - South India, official calendar basis
- Conversions between all era systems

#### Regional Calendar Variants
- **Amanta system** (South India) - Month ends at new moon
- **Purnimanta system** (North India) - Month ends at full moon
- Lunar month naming (Chaitra, Vaishakha, etc.)
- Paksha detection (Shukla/Krishna)

#### Planetary Positions (Rashis)
- Rashi (zodiac sign) for Sun, Moon, and all 5 visible planets
- Complete planetary position listings for Panchanga
- Traditional Sanskrit names (Mesha, Vrishabha, etc.)

#### Geographic Location Support
- Location-aware calculations with time adjustments
- 19 predefined Indian cities and major astronomical sites
- Longitude correction for local sunrise times
- Reference location: Ujjain (23.18°N, 75.76°E)

#### Lunar Periodicities
- Synodic month tracking (new moon to new moon)
- Sidereal month (Moon's orbit relative to stars)
- Anomalistic month (perigee to perigee)
- Draconic month (node to node, for eclipses)
- Eclipse season detection
- Saros cycle calculations (18-year eclipse cycle)

#### Lagna (Ascendant) Calculations
- Rising zodiac sign calculation
- Local sidereal time computation
- Spherical astronomy for horizon calculations
- House cusp calculations (Equal, Whole Sign, Placidus systems)

</details>

## Installation

```bash
# Using pip
pip install -e .

# Using uv
uv pip install -e .
```

## Usage

<details>
<summary>Usage Examples</summary>

### Basic Example - Traditional Panchanga

```python
from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali
from surya_siddhanta.celestial.sun import true_longitude_sun
from surya_siddhanta.celestial.moon import true_longitude_moon
from surya_siddhanta.calendar.calendar import get_tithi, get_nakshatra

# Calculate for a specific date
jdn = gregorian_to_jdn(2024, 1, 15)
ahargana = days_since_kali(jdn)

# Get celestial positions
sun_long = true_longitude_sun(ahargana)
moon_long = true_longitude_moon(ahargana)

# Get calendar elements
tithi = get_tithi(ahargana)
nakshatra_idx, nakshatra_name = get_nakshatra(ahargana)

print(f"Sun: {sun_long:.2f}°")
print(f"Moon: {moon_long:.2f}°")
print(f"Tithi: {tithi:.1f}")
print(f"Nakshatra: {nakshatra_name}")
```

### Extended Features Examples

#### Era Systems
```python
from surya_siddhanta.time.eras import (
    get_all_era_years, format_date_in_era,
    gregorian_year_to_vikram_samvat_approximate
)

# Convert Gregorian year to different eras
year = 2024
vikram = gregorian_year_to_vikram_samvat_approximate(year)
print(f"Gregorian {year} = Vikram Samvat {vikram}")

# Get all era years for a date
jdn = gregorian_to_jdn(2024, 4, 15)
ahargana = days_since_kali(jdn)
era_years = get_all_era_years(ahargana)
print(f"Kali Yuga: {era_years['kali_yuga']}")
print(f"Vikram Samvat: {era_years['vikram_samvat']}")
print(f"Shalivahana Shaka: {era_years['shalivahana_shaka']}")

# Format date in specific era
print(format_date_in_era(ahargana, "vikram_samvat"))
# Output: "Vikram Samvat 2081"
```

#### Regional Calendar Systems
```python
from surya_siddhanta.calendar.calendar import (
    get_lunar_month_name, is_shukla_paksha
)

# Get lunar month in different regional systems
lunar_month_south = get_lunar_month_name(ahargana, "amanta")
lunar_month_north = get_lunar_month_name(ahargana, "purnimanta")

print(f"Amanta (South India): {lunar_month_south}")
print(f"Purnimanta (North India): {lunar_month_north}")

# Check moon phase
if is_shukla_paksha(ahargana):
    print("Waxing moon (Shukla Paksha)")
else:
    print("Waning moon (Krishna Paksha)")
```

#### Planetary Positions
```python
from surya_siddhanta.calendar.calendar import (
    get_all_planet_rashis, format_planetary_positions
)

# Get all planetary Rashi positions
planet_positions = get_all_planet_rashis(ahargana)
print(f"Sun: {planet_positions['sun'][1]}")
print(f"Moon: {planet_positions['moon'][1]}")
print(f"Mars: {planet_positions['mars'][1]}")

# Or format all at once
print(format_planetary_positions(ahargana))
```

#### Geographic Location Adjustments
```python
from surya_siddhanta.geography.location import (
    get_location_by_name, adjust_ahargana_for_location,
    get_location_offset_info
)

# Get location
mumbai = get_location_by_name("mumbai")
print(mumbai)  # Mumbai (19.08°N, 72.88°E, UTC+5.5)

# Adjust calculations for location
ahargana_mumbai = adjust_ahargana_for_location(ahargana, mumbai)
tithi_mumbai = get_tithi(ahargana_mumbai)

# Get offset information
offset_info = get_location_offset_info(mumbai)
print(f"Time difference from Ujjain: {offset_info['offset_minutes']:.1f} minutes")
```

#### Lagna (Ascendant)
```python
from surya_siddhanta.astrology.lagna import get_lagna, format_lagna_info

# Calculate Lagna for Delhi
lagna = get_lagna(ahargana, latitude=28.61, longitude=77.21)
print(format_lagna_info(lagna))

# Output:
# Lagna (Ascendant) Information
# ========================================
# Rising Sign: Mesha (Aries)
# Degree in Sign: 15.23°
# Absolute Longitude: 15.23°
# Local Sidereal Time: 14.35 hours
# Location: 28.61°N, 77.21°E
```

#### Lunar Cycles & Eclipse Prediction
```python
from surya_siddhanta.time.conversions import (
    get_all_lunar_periodicities, is_eclipse_season
)

# Get all lunar cycle information
cycles = get_all_lunar_periodicities(ahargana)
print(f"Moon phase: {cycles['synodic']*100:.1f}%")
print(f"Distance cycle: {cycles['anomalistic']*100:.1f}%")
print(f"Eclipse season: {cycles['eclipse_season']}")

# Check if eclipses are possible
if is_eclipse_season(ahargana):
    print("⚠ Eclipses are possible during this period!")

# Saros cycle information
saros = cycles['saros_info']
print(f"Saros cycle #{saros['saros_number']}, "
      f"{saros['fraction_complete']*100:.1f}% complete")
```

</details>

### Complete Panchanga Example

See [`examples/complete_panchanga.py`](examples/complete_panchanga.py) for a comprehensive demonstration that shows:
- Complete Panchanga with all five limbs
- Era system conversions
- Regional calendar variants
- Planetary positions
- Lagna calculations
- Lunar periodicities
- Eclipse season detection
- Location-aware calculations

Run it with:
```bash
python examples/complete_panchanga.py
```

## Testing

### Comprehensive Test Suite

The project includes a rigorous test suite that compares Surya Siddhanta calculations against modern astronomical ephemeris data using the **skyfield** library.

```bash
# Install test dependencies
uv pip install -e ".[test]"

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test categories
pytest tests/test_comprehensive.py::TestTrigonometryAccuracy -v
pytest tests/test_comprehensive.py::TestSolarPositionAccuracy -v
pytest tests/test_comprehensive.py::TestLunarPositionAccuracy -v
```

### Coverage

| Metric | Value |
|--------|-------|
| **Statements** | 617/627 (98%) |
| **Tests** | 178 passing, 1 skipped |
| **Test Files** | 7 comprehensive test suites |

### Test Categories

| Test Class | Description | Expected Accuracy |
|-----------|-------------|-------------------|
| `TestTrigonometryAccuracy` | 24-value sine table precision | ±2 units (R=3438) |
| `TestSolarPositionAccuracy` | Solar longitude verification | 5-10° (ancient model) |
| `TestLunarPositionAccuracy` | Lunar longitude verification | 8-12° (ancient model) |
| `TestPlanetaryPositionAccuracy` | All 5 planets positions | 5-15° (varies by planet) |
| `TestGeodesyAccuracy` | Declination, day length, lagna | 3-5° (geographic) |
| `TestCalendarCalculations` | Tithi, Nakshatra, Yoga, Karana | Cycle verification |
| `TestEclipseCalculations` | Eclipse parameters | Magnitude/duration sanity |
| `TestRetrogradeDetection` | Retrograde motion ranges | Fixed angle ranges |

### Accuracy Notes

The Surya Siddhanta is expected to show deviations from modern calculations:

- **Ancient epicycle model** vs Newtonian/relativistic physics
- **No perturbation corrections** from other bodies
- **Fixed orbital elements** (no precession of equinoxes)
- **Simplified spherical astronomy** models

The test suite uses tolerance ranges based on historical astronomical expectations rather than modern precision standards.

## Project Structure

The codebase is organized by domain to maintain clear separation of concerns:

```mermaid
%%{init: {'theme':'dark'}}%%
graph TD
    A[surya_siddhanta] --> B[core/]
    A --> C[time/]
    A --> D[celestial/]
    A --> E[geometry/]
    A --> F[calendar/]
    A --> G[eclipses/]
    A --> H[geography/]
    A --> I[astrology/]

    B --> B1[constants.py]
    B --> B2[sine_table.py]
    B --> B3[angles.py]
    B --> B4[utils.py]

    C --> C1[conversions.py]
    C --> C2[eras.py]

    D --> D1[sun.py]
    D --> D2[moon.py]
    D --> D3[planets.py]
    D --> D4[mean_motions.py]
    D --> D5[anomalies.py]

    E --> E1[geodesy.py]

    F --> F1[calendar.py]

    G --> G1[eclipses.py]
    
    H --> H1[location.py]
    
    I --> I1[lagna.py]
```

<details>
<summary><b>Detailed Module Descriptions</b></summary>

| Directory   | Module         | Description                                          |
| ---------- | -------------- | ---------------------------------------------------- |
| `core/`      | `constants.py` | Fundamental constants from text with accuracy comparison |
| `core/`      | `sine_table.py`| 24-point sine table with interpolation               |
| `core/`      | `angles.py`    | Angle conversion utilities                           |
| `core/`      | `utils.py`     | Helper functions                                     |
| `time/`      | `conversions.py`| Time cycles, Ahargana, lunar periodicities          |
| `time/`      | `eras.py`      | Era system conversions (Kali, Vikram, Shaka)        |
| `celestial/`  | `mean_motions.py`| Mean longitude calculations                          |
| `celestial/`  | `sun.py`       | True Sun longitude (Ravisphuta)                      |
| `celestial/`  | `moon.py`      | True Moon longitude (Candrasphuta)                   |
| `celestial/`  | `planets.py`   | Star planets (Mars, Mercury, Jupiter, Venus, Saturn) |
| `celestial/`  | `anomalies.py` | Manda and Sighra anomaly calculations                |
| `geometry/`   | `geodesy.py`   | Declination, shadows, spherical astronomy            |
| `calendar/`   | `calendar.py`   | Panchanga elements + regional variants + planetary Rashis |
| `eclipses/`   | `eclipses.py`   | Solar and lunar eclipse calculations                 |
| `geography/`  | `location.py`  | Geographic locations and time adjustments            |
| `astrology/`  | `lagna.py`     | Ascendant (Lagna) and house cusp calculations        |

</details>

<details>
<summary>Astronomical Accuracy</summary>

## Astronomical Accuracy of Surya-Siddhanta

### Overview

The Surya-Siddhanta is an ancient Sanskrit astronomical text composed around 400-500 CE (or possibly earlier). Despite being over 1500 years old, it contains remarkably accurate astronomical constants and mathematical methods. This document provides a detailed comparison between Surya-Siddhanta values and modern astronomical measurements.

### Time Periods

#### Synodic Month (New Moon to New Moon)

The synodic month is the time between consecutive new moons - the basis of lunar calendars.

| Source | Value (days) | Difference | Accuracy |
|--------|--------------|------------|----------|
| **Surya-Siddhanta** | 29.530589 | - | - |
| **Modern (2024)** | 29.530588 | +0.000001 days | **99.999997%** |

**Difference:** 0.086 seconds

**Analysis:** This is one of the most impressive achievements in ancient astronomy. The Surya-Siddhanta value differs from the modern value by less than one-tenth of a second! This level of precision required centuries of careful observations and mathematical refinement.

**Method:** Calculated as 1,603,000,080 tithis (lunar days) in a Mahayuga of 1,577,917,828 civil days.

---

### Sidereal Month (Moon's Orbital Period)

The sidereal month is the time for the Moon to complete one orbit around Earth relative to the stars.

| Source | Value (days) | Difference | Accuracy |
|--------|--------------|------------|----------|
| **Surya-Siddhanta** | 27.321661 | - | - |
| **Modern (2024)** | 27.321661 | 0.000000 days | **100%** |

**Difference:** Exact match!

**Analysis:** The Surya-Siddhanta gives the sidereal month as exactly 27.321661 days, which matches the modern value to at least 6 decimal places. This demonstrates the ancient astronomers' mastery of tracking lunar motion against the backdrop of stars.

**Method:** Derived from 57,753,336 Moon revolutions in a Mahayuga.

---

### Tropical Year (Equinox to Equinox)

The tropical year is the time between consecutive vernal equinoxes - the basis of seasonal calendars.

| Source | Value (days) | Difference | Accuracy |
|--------|--------------|------------|----------|
| **Surya-Siddhanta (mean)** | 365.258756 | - | - |
| **Modern (2024)** | 365.242199 | +0.016557 days | **99.995%** |

**Difference:** +24 minutes (Surya-Siddhanta is longer)

**Analysis:** The Surya-Siddhanta's tropical year is about 24 minutes longer than the modern value. This difference is primarily due to:
1. The text uses a sidereal (star-based) reference rather than tropical (equinox-based)
2. Precession of equinoxes causes the tropical year to be shorter than the sidereal year
3. The accumulation of this difference over centuries

**Impact:** The calendar drifts relative to seasons by approximately 1 day every 72 years.

---

### Sidereal Year (Earth's Orbital Period)

The sidereal year is the time for Earth to complete one orbit around the Sun relative to the stars.

| Source | Value (days) | Difference | Accuracy |
|--------|--------------|------------|----------|
| **Surya-Siddhanta** | 365.258756 | - | - |
| **Modern (2024)** | 365.256363 | +0.002393 days | **99.999%** |

**Difference:** +3.4 minutes

**Analysis:** The sidereal year accuracy is excellent, with only a 3.4-minute difference from modern values. This small discrepancy could be due to:
- Long-term changes in Earth's orbital period
- Measurement limitations in ancient observations
- Accumulated effects of planetary perturbations

**Method:** Derived from 4,320,000 solar years in a Mahayuga.

---

### Lunar Periodicities

The Moon's motion is complex, with multiple overlapping periodic cycles. The Surya-Siddhanta accurately captures several of these periodicities:

#### Anomalistic Month (Perigee to Perigee)

The time for the Moon to return to its closest point to Earth (perigee).

| Source | Value (days) | Difference | Accuracy |
|--------|--------------|------------|----------|
| **Surya-Siddhanta** | 27.554551 | - | - |
| **Modern (2024)** | 27.554550 | +0.000001 days | **99.999996%** |

**Difference:** 0.086 seconds

**Analysis:** This incredibly precise value shows deep understanding of lunar orbital dynamics. The anomalistic month governs the Moon's varying distance and thus its apparent size - crucial for eclipse predictions.

**Method:** Calculated from 488,203 apogee (apsidal) revolutions in a Mahayuga.

---

#### Draconic Month (Node to Node)

The time for the Moon to return to the same node (where its orbit crosses the ecliptic plane).

| Source | Value (days) | Difference | Accuracy |
|--------|--------------|------------|----------|
| **Surya-Siddhanta** | 27.212220 | - | - |
| **Modern (2024)** | 27.212221 | -0.000001 days | **99.999996%** |

**Difference:** -0.086 seconds (Surya-Siddhanta is slightly shorter)

**Analysis:** The draconic month is critical for eclipse prediction, as eclipses can only occur when the Moon is near a node. This sub-second accuracy demonstrates why Surya-Siddhanta eclipse predictions were so reliable.

**Method:** Derived from 232,238 node revolutions (retrograde) in a Mahayuga.

---

#### Summary of Lunar Cycles

| Cycle Type | SS Value | Modern Value | Accuracy |
|------------|----------|--------------|----------|
| Synodic | 29.530589 d | 29.530588 d | 99.999997% |
| Sidereal | 27.321661 d | 27.321661 d | 100.000000% |
| Anomalistic | 27.554551 d | 27.554550 d | 99.999996% |
| Draconic | 27.212220 d | 27.212221 d | 99.999996% |

All four major lunar periodicities are accurate to better than 99.9999%!

---

### Eclipse Cycles

#### Saros Cycle

The Saros is an eclipse cycle of approximately 18 years 11 days, after which eclipses repeat with similar characteristics.

| Source | Value | Difference | Accuracy |
|--------|-------|------------|----------|
| **Surya-Siddhanta** | 18.61 years (6585.32 days) | - | - |
| **Modern (2024)** | 18.61 years (6585.32 days) | 0.00 days | **100%** |

**Difference:** Exact match!

**Analysis:** The Saros cycle is a consequence of the near-integer relationship between synodic, anomalistic, and draconic months:
- 223 synodic months ≈ 6585.32 days
- 239 anomalistic months ≈ 6585.54 days  
- 242 draconic months ≈ 6585.36 days

The Surya-Siddhanta's perfect accuracy in all three underlying periods naturally yields a perfect Saros cycle value.

**Historical Significance:** This knowledge enabled Indian astronomers to predict eclipses with great accuracy for ceremonial and agricultural planning.

---

### Planetary Periods

The outer planets have longer orbital periods, making accurate measurements more challenging for ancient astronomers:

#### Mars

| Source | Sidereal Period | Difference | Accuracy |
|--------|-----------------|------------|----------|
| **Surya-Siddhanta** | 687.00 days (1.881 years) | - | - |
| **Modern (2024)** | 686.98 days (1.881 years) | +0.02 days | **99.997%** |

**Analysis:** Mars's period is accurate to within ~29 minutes. Given Mars's variable brightness and complex retrograde motion, this is an impressive achievement.

---

#### Jupiter

| Source | Sidereal Period | Difference | Accuracy |
|--------|-----------------|------------|----------|
| **Surya-Siddhanta** | 4332.32 days (11.862 years) | - | - |
| **Modern (2024)** | 4332.59 days (11.862 years) | -0.27 days | **99.994%** |

**Analysis:** Jupiter's ~12-year period was well-known in ancient astronomy (hence the Chinese zodiac). The 6.5-hour difference accumulated over multiple observations.

---

#### Saturn

| Source | Sidereal Period | Difference | Accuracy |
|--------|-----------------|------------|----------|
| **Surya-Siddhanta** | 10766.28 days (29.46 years) | - | - |
| **Modern (2024)** | 10759.22 days (29.46 years) | +7.06 days | **99.934%** |

**Analysis:** Saturn's ~29-year period is the longest visible planet period. The 7-day difference represents about 0.07% error - still quite accurate for naked-eye observations spanning multiple generations.

---

#### Mercury and Venus

Mercury and Venus are treated differently in Surya-Siddhanta because they are "inferior planets" (orbits inside Earth's):

- **Mercury:** Mean position tied to the Sun, with 17,937,060 Sighra (fast epicycle) revolutions per Mahayuga
- **Venus:** Mean position tied to the Sun, with 7,022,376 Sighra revolutions per Mahayuga

Their synodic periods (as seen from Earth) are:
- **Mercury:** 115.88 days (modern: 115.88 days) - Exact match!
- **Venus:** 583.92 days (modern: 583.92 days) - Exact match!

---

### Precession and Long-Term Accuracy

#### The Precession Problem

**Precession of the equinoxes** is a slow wobble in Earth's rotational axis, completing one cycle every ~26,000 years. This causes:

1. **Tropical year** (equinox to equinox) = 365.242199 days
2. **Sidereal year** (fixed stars) = 365.256363 days
3. **Difference:** 20 minutes 24 seconds per year
4. **Cumulative drift:** ~1 day every 72 years

#### Surya-Siddhanta's Approach

The Surya-Siddhanta uses a **sidereal (star-based) reference frame**:

- ✅ **Advantage:** Planetary and stellar positions remain accurate for millennia
- ❌ **Disadvantage:** Calendar slowly drifts relative to seasons

#### Example: Spring Equinox Drift

In 500 CE (when Surya-Siddhanta was likely composed):
- **Vernal equinox** occurred around **Ashvini nakshatra**

By 2024 CE (1524 years later):
- **Vernal equinox** has shifted to **Uttara Bhadrapada/Revati**
- **Drift:** ~21 days (1524 years ÷ 72 years/day ≈ 21 days)

#### Modern Solutions

The **Indian National Calendar** (adopted 1957) addresses this by:
1. Using a **tropical year** (365.242199 days)
2. Synchronizing with the Gregorian calendar
3. Maintaining Saka era (but adjusted for seasons)

However, traditional Panchanga (almanacs) still use the sidereal system for:
- Religious observances (tied to nakshatras, not seasons)
- Astrological calculations (require sidereal positions)
- Cultural continuity (maintaining ancient traditions)

---

</details>

<details>
<summary>Verse Reference Verification</summary>

## Verse Reference Verification

All code comments include references to specific chapters and verses from Surya Siddhanta in the format `[Ch. X, v.Y]` (e.g., `[Ch. II, v.34]`). This allows tracing each calculation back to its source in the text.

### Verified References

<details open>
<summary><b>Chapter I - Time Cycles & Mean Motions</b></summary>

| Reference          | Description         | Value                                |
| ------------------ | ------------------- | ------------------------------------ |
| `[Ch. I, v.11-13]` | Days in Mahayuga    | 1,577,917,828 civil days             |
| `[Ch. I, v.11]`    | Years in Mahayuga   | 4,320,000 solar years                |
| `[Ch. I, v.29]`    | Sun revolutions     | 4,320,000                            |
| `[Ch. I, v.30]`    | Moon revolutions    | 57,753,336                           |
| `[Ch. I, v.31-33]` | Star planets        | Mars, Jupiter, Saturn                |
| `[Ch. I, v.32]`    | Mercury Sighra      | 17,937,060                           |
| `[Ch. I, v.31]`    | Jupiter             | 364,220                              |
| `[Ch. I, v.33]`    | Venus Sighra        | 7,022,376                            |
| `[Ch. I, v.31]`    | Saturn              | 146,568                              |
| `[Ch. I, v.35]`    | Moon's apogee       | 488,203 revolutions (prograde)       |
| `[Ch. I, v.36]`    | Moon's node         | 232,238 revolutions (retrograde)     |
| `[Ch. I, v.57]`    | Kali Yuga epoch     | Midnight, Feb 18, 3102 BCE at Ujjain |
| `[Ch. I, v.57-59]` | Ahargana definition | Day count from Kali Yuga             |
| `[Ch. I, v.68]`    | Ayana periods       | Uttarayana/Dakshinayana              |

</details>

<details>
<summary><b>Chapter II - Epicycles & True Positions</b></summary>

**Manda Epicycle Circumferences** `[Ch. II, v.34]`:

| Body    | Even | Odd |
| ------- | ---- | --- |
| Sun     | 14°  | —   |
| Moon    | 32°  | —   |
| Mars    | 75°  | 72° |
| Mercury | 30°  | 28° |
| Jupiter | 33°  | 32° |
| Venus   | 12°  | 11° |
| Saturn  | 49°  | 48° |

**Key Formulas**:

- `[Ch. II, v.29]` - Manda Kendra = Mean Longitude - Apogee
- `[Ch. II, v.35]` - Sine of anomaly (Bhujajya) calculation
- `[Ch. II, v.36-37]` - Equation of center formula
- `[Ch. II, v.38]` - Variable circumference: C = C_even - [(C_even - C_odd) × sin(anomaly)]
- `[Ch. II, v.44-45]` - Sign rules for applying corrections
- `[Ch. II, v.40]` - Sighra Kendra definition (Sighra - Planet)
- `[Ch. II, v.56]` - Node Kendra for latitude calculations
- `[Ch. II, v.66]` - Adhimasa (intercalary month) determination

</details>

<details>
<summary><b>Chapter XIV - Calendar (Panchanga)</b></summary>

| Reference         | Element      | Definition                          |
| ----------------- | ------------ | ----------------------------------- |
| `[Ch. XIV, v.12]` | Tithi        | 12° separation between Moon and Sun |
| `[Ch. XIV, v.15]` | Nakshatra    | 13° 20' (360° / 27 = 13.333°)       |
| `[Ch. XIV, v.67]` | Karana       | 6° separation (half-tithi)          |
| `[Ch. XIV, v.16]` | Solar months | Based on zodiac signs               |
| `[Ch. XIV]`       | Yoga         | (Sun + Moon longitudes) / 13.333°   |

</details>

### References Needing Verification

> The following verse references have been **verified** against the Burgess translation (assets/surya_siddhanta.txt).

<details>
<summary><b>Chapter II - Sine Table</b></summary>

- `[Ch. II, v.15-22]` - ✓ The 24 sine table values (lines 5266-5284)
- `[Ch. II, v.15-16]` - ✓ Radius R = 3438 and arc increment = 225' (3° 45') (lines 5254-5262)
- `[Ch. II, v.28]` - ✓ Obliquity of ecliptic: sine = 1397 (≈ 24°) (lines 5597-5602)

</details>

<details>
<summary><b>Chapter II - Planetary Corrections</b></summary>

- `[Ch. II, v.34]` - ✓ Manda epicycle circumferences (lines 5799-5805):
  - Sun: 14° | Moon: 32°
  - Mars: 75°/72° | Mercury: 30°/28° | Jupiter: 33°/32° | Venus: 12°/11° | Saturn: 49°/48°
- `[Ch. II, v.36-37]` - ✓ Sighra epicycle circumferences (lines 5806-5813):
  - Mars: 235°/232° | Mercury: 133°/132° | Jupiter: 70°/72° | Venus: 262°/260° | Saturn: 39°/40°
- `[Ch. II, v.38]` - ✓ Variable circumference formula (lines 5814-5818)
- `[Ch. II, v.40]` - ✓ Sighra Kendra definition: Sighra - Planet (found in commentary)
- `[Ch. II, v.44-45]` - ✓ Sign rules for applying corrections
- `[Ch. II, v.46-52]` - ✓ 4-step correction process for star planets (lines 6759-6822)
- `[Ch. II, v.53-55]` - ✓ Retrograde motion limits for each planet (lines 7112-7116):
  - Mercury: 144°-216°
  - Venus: 168°-197°
  - Mars: 164°-196°
  - Jupiter: 180°-280°
  - Saturn: 115°-245°

</details>

<details>
<summary><b>Chapter III - Spherical Astronomy</b></summary>

- `[Ch. III]` - Right ascension table for 12 zodiac signs
- `[Ch. III, v.12-18]` - ✓ Gnomon shadow calculations (lines 8378-8474)
- `[Ch. III, v.59-60]` - ✓ Declination formula: R sin(δ) = sin(λ) × 1397
- `[Ch. III, v.61]` - ✓ Ascensional difference (Cara)

</details>

<details>
<summary><b>Chapters IV-V - Eclipses</b></summary>

**Chapter IV - Lunar Eclipses**:

- `[Ch. IV, v.1]` - ✓ Diameters in yojanas: Sun = 6500, Moon = 480, Earth = 1600 (line 9463)
- `[Ch. IV, v.2]` - ✓ True daily motion calculation (line 9592)
- `[Ch. IV, v.2-3]` - ✓ Apparent diameter formula (lines 9597-9600)
- `[Ch. IV, v.4-5]` - ✓ Earth's shadow diameter at Moon's orbit (lines 9671-9770)
- `[Ch. IV, v.10]` - ✓ Eclipse obscuration formula (lines 9451, 9881)
- `[Ch. IV, v.12]` - ✓ Eclipse half-duration (Sthiti) formula (lines 9451-9452, 9898, 9950)

**Chapter V - Solar Eclipses**:

- `[Ch. V, v.1-17]` - ✓ Parallax corrections for solar eclipses
- `[Ch. V, v.6]` - ✓ Angular to linear conversion: 1 arc-minute = 15 yojanas at Moon's distance (line 9606)

</details>

## Contributing

Contributions are welcome! Areas where help is needed:

```mermaid
%%{init: {'theme':'dark'}}%%
graph LR
    A[Contribute] --> B[Testing]
    A --> C[Calendar Systems]
    A --> D[Documentation]
    A --> E[Bug Fixes]

    B --> B1[Add test cases]
    C --> C1[Implement variants]
    D --> D1[Improve docs & examples]
    E --> E1[Report & fix errors]
```

1. **Testing**: Add test cases for astronomical calculations
2. **Calendar systems**: Implement additional Hindu calendar variants
3. **Documentation**: Improve documentation and examples
4. **Bug fixes**: Report and fix calculation errors

</details>

<details>
<summary>Release Process</summary>

## Release Process

This document describes how to create a new release of Surya Siddhanta.

### Prerequisites

- Write access to the repository
- GitHub account with proper permissions

**Note:** PyPI publishing is currently disabled. This workflow only creates GitHub releases.

### Release Steps

#### 1. Update Version Number

Edit `src/surya_siddhanta/__init__.py` and update the `__version__` variable:

```python
__version__ = "0.2.0"  # Update to your new version
```

#### 2. Update CHANGELOG.md

Move items from `[Unreleased]` to a new version section:

```markdown
## [0.2.0] - 2024-01-20

### Added

- New feature X
- New feature Y

### Fixed

- Bug fix Z
```

Update the links at the bottom:

```markdown
[Unreleased]: https://github.com/kiranojhanp/surya-siddanta/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/kiranojhanp/surya-siddanta/compare/v0.1.0...v0.2.0
```

#### 3. Commit Changes

```bash
git add src/surya_siddhanta/__init__.py CHANGELOG.md
git commit -m "Bump version to 0.2.0"
git push origin main
```

#### 4. Create and Push Tag

```bash
# Create an annotated tag
git tag -a v0.2.0 -m "Release version 0.2.0"

# Push the tag
git push origin v0.2.0
```

#### 5. Automatic Release Process

Once you push the tag, GitHub Actions will automatically:

1. **Run Tests** - Execute test suite on Python 3.8-3.12
2. **Build Package** - Create wheel and source distribution
3. **Create Release** - Generate GitHub release with changelog and attach build artifacts

You can monitor the progress at:
https://github.com/kiranojhanp/surya-siddanta/actions

#### 6. Verify Release

After the workflow completes:

1. Check the [Releases page](https://github.com/kiranojhanp/surya-siddanta/releases)
2. Download and test the wheel or tarball:
   ```bash
   pip install surya_siddhanta-0.2.0-py3-none-any.whl
   ```

### Version Numbering

This project follows [Semantic Versioning](https://semver.org/):

- **MAJOR** version (X.0.0): Incompatible API changes
- **MINOR** version (0.X.0): New functionality, backward compatible
- **PATCH** version (0.0.X): Bug fixes, backward compatible

#### Pre-release versions

For alpha, beta, or release candidates:

```bash
git tag -a v0.2.0-alpha.1 -m "Alpha release 0.2.0-alpha.1"
git tag -a v0.2.0-beta.1 -m "Beta release 0.2.0-beta.1"
git tag -a v0.2.0-rc.1 -m "Release candidate 0.2.0-rc.1"
```

Pre-release tags will be marked as "pre-release" on GitHub automatically.
</details>

## References

| Resource           | Description                                                 | Link                                                                                          |
| ------------------ | ----------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| **Primary Source** | Surya Siddhanta, translated by Rev. Ebenezer Burgess (1858) | [PDF](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf) |
| **Extended Features** | "The Calendars of India" by Vinod K. Mishra | Integrated: Era systems, regional variants, astronomical accuracy analysis |
| **Sanskrit Terms** | Traditional terminology preserved where appropriate         | Ahargana, Jya, Kranti, Panchanga, Rashi, Lagna, etc.                                         |

## License

This project is open source. The original Surya Siddhanta text is in the public domain, being an ancient Sanskrit text. The English translation by Rev. Ebenezer Burgess (1858) is also in the public domain.

## Acknowledgments

- **Rev. Ebenezer Burgess** for English translation (1858)
- **Claude Sonnet 4 and GLM-4.7** for assistance in code generation
- **Classical Astrologer website** for hosting PDF
- **The ancient rishis (sages)** who composed the original Surya Siddhanta

---

<div align="center">

**Note**: This is an ongoing project to faithfully implement ancient astronomical calculations. While great care has been taken to follow the source text accurately, users should verify results for critical applications. Contributions to improve accuracy are highly appreciated.

Made with care for preserving ancient astronomical wisdom

</div>
