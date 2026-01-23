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
[Accuracy](#ancient-vs-modern-accuracy) •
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

## Ancient vs Modern Accuracy

One of the most remarkable aspects of Surya Siddhanta is its astronomical precision. The following chart compares key astronomical constants from this ancient text (circa 400-500 CE) with modern measurements:

```mermaid
%%{init: {'theme':'dark', 'themeVariables': {'fontSize':'14px'}}}%%
graph TD
    subgraph "🌙 LUNAR PERIODS - Exceptional Accuracy"
        L1["<b>Synodic Month</b><br/>(New Moon to New Moon)<br/><br/>Ancient: 29.530589 days<br/>Modern: 29.530588 days<br/><b>Difference: 0.086 seconds</b><br/>✅ 99.999997% accurate"]
        L2["<b>Sidereal Month</b><br/>(Orbital Period)<br/><br/>Ancient: 27.321661 days<br/>Modern: 27.321661 days<br/><b>Difference: EXACT MATCH</b><br/>✅ 100% accurate"]
        L3["<b>Anomalistic Month</b><br/>(Perigee to Perigee)<br/><br/>Ancient: 27.554551 days<br/>Modern: 27.554550 days<br/><b>Difference: 0.086 seconds</b><br/>✅ 99.999996% accurate"]
        L4["<b>Draconic Month</b><br/>(Node to Node)<br/><br/>Ancient: 27.212220 days<br/>Modern: 27.212221 days<br/><b>Difference: 0.086 seconds</b><br/>✅ 99.999996% accurate"]
    end

    subgraph "☀️ SOLAR PERIODS - High Accuracy"
        S1["<b>Sidereal Year</b><br/>(Earth's Orbit)<br/><br/>Ancient: 365.258756 days<br/>Modern: 365.256363 days<br/><b>Difference: 3.4 minutes</b><br/>✅ 99.999% accurate"]
        S2["<b>Tropical Year</b><br/>(Equinox to Equinox)<br/><br/>Ancient: 365.258756 days<br/>Modern: 365.242199 days<br/><b>Difference: 24 minutes</b><br/>⚠️ 99.995% accurate<br/><i>Uses sidereal reference</i>"]
    end

    subgraph "🪐 PLANETARY PERIODS - Good Accuracy"
        P1["<b>Mars</b><br/><br/>Ancient: 687.00 days<br/>Modern: 686.98 days<br/><b>Difference: 29 minutes</b><br/>✅ 99.997% accurate"]
        P2["<b>Jupiter</b><br/><br/>Ancient: 4332.32 days<br/>Modern: 4332.59 days<br/><b>Difference: 6.5 hours</b><br/>✅ 99.994% accurate"]
        P3["<b>Saturn</b><br/><br/>Ancient: 10766.28 days<br/>Modern: 10759.22 days<br/><b>Difference: 7 days</b><br/>⚠️ 99.934% accurate"]
        P4["<b>Mercury & Venus</b><br/><br/>Synodic Periods<br/><b>EXACT MATCH</b><br/>✅ 100% accurate<br/><i>Inferior planets model</i>"]
    end

    subgraph "🌑 ECLIPSE CYCLES - Perfect Accuracy"
        E1["<b>Saros Cycle</b><br/>(Eclipse Repetition)<br/><br/>Ancient: 6585.32 days<br/>Modern: 6585.32 days<br/><b>Difference: EXACT MATCH</b><br/>✅ 100% accurate<br/><i>Enables eclipse prediction</i>"]
    end

    style L1 fill:#1a4d2e,stroke:#4caf50,stroke-width:2px,color:#fff
    style L2 fill:#1a4d2e,stroke:#4caf50,stroke-width:3px,color:#fff
    style L3 fill:#1a4d2e,stroke:#4caf50,stroke-width:2px,color:#fff
    style L4 fill:#1a4d2e,stroke:#4caf50,stroke-width:2px,color:#fff
    style S1 fill:#1a3a5d,stroke:#2196f3,stroke-width:2px,color:#fff
    style S2 fill:#1a3a5d,stroke:#ff9800,stroke-width:2px,color:#fff
    style P1 fill:#3d1f4d,stroke:#9c27b0,stroke-width:2px,color:#fff
    style P2 fill:#3d1f4d,stroke:#9c27b0,stroke-width:2px,color:#fff
    style P3 fill:#3d1f4d,stroke:#ff9800,stroke-width:2px,color:#fff
    style P4 fill:#3d1f4d,stroke:#9c27b0,stroke-width:3px,color:#fff
    style E1 fill:#4d1f1f,stroke:#4caf50,stroke-width:3px,color:#fff
```

### Key Insights

- **Sub-second precision** in lunar periods - achieved without telescopes or modern instruments
- **Perfect accuracy** for synodic relationships critical to eclipse prediction
- **Sidereal reference frame** causes tropical year drift (~1 day/72 years) but maintains stellar accuracy
- **Planetary measurements** within 99.9%+ accuracy despite complex retrograde motions
- Based on centuries of naked-eye observations and mathematical refinement

## Features

This implementation covers major topics from Surya Siddhanta:

```mermaid
%%{init: {'theme':'base'}}%%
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

The project includes a comprehensive test suite comparing Surya Siddhanta calculations against modern astronomical data (via **skyfield** library).

```bash
# Install and run tests
uv pip install -e ".[test]"
pytest tests/ -v

# Coverage report
pytest tests/ --cov=src --cov-report=html
```

**Current Coverage:** 617/627 statements (98%) | 178 tests passing | 7 test suites

<details>
<summary><b>Test Categories & Expected Accuracy</b></summary>

| Test Class                      | Description                    | Expected Tolerance       |
| ------------------------------- | ------------------------------ | ------------------------ |
| `TestTrigonometryAccuracy`      | 24-value sine table            | ±2 units (R=3438)        |
| `TestSolarPositionAccuracy`     | Solar longitude                | 5-10° (epicycle model)   |
| `TestLunarPositionAccuracy`     | Lunar longitude                | 8-12° (epicycle model)   |
| `TestPlanetaryPositionAccuracy` | All 5 visible planets          | 5-15° (varies by planet) |
| `TestGeodesyAccuracy`           | Declination, day length, lagna | 3-5°                     |
| `TestCalendarCalculations`      | Tithi, Nakshatra, Yoga, Karana | Cycle verification       |
| `TestEclipseCalculations`       | Eclipse parameters             | Sanity checks            |
| `TestRetrogradeDetection`       | Retrograde motion              | Fixed angle ranges       |

**Why deviations occur:**

- Ancient epicycle model vs Newtonian physics
- No planetary perturbation corrections
- Fixed orbital elements (no precession)
- Simplified spherical astronomy

Tolerances reflect historical astronomical expectations, not modern precision standards.

</details>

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

| Directory    | Module            | Description                                               |
| ------------ | ----------------- | --------------------------------------------------------- |
| `core/`      | `constants.py`    | Fundamental constants from text with accuracy comparison  |
| `core/`      | `sine_table.py`   | 24-point sine table with interpolation                    |
| `core/`      | `angles.py`       | Angle conversion utilities                                |
| `core/`      | `utils.py`        | Helper functions                                          |
| `time/`      | `conversions.py`  | Time cycles, Ahargana, lunar periodicities                |
| `time/`      | `eras.py`         | Era system conversions (Kali, Vikram, Shaka)              |
| `celestial/` | `mean_motions.py` | Mean longitude calculations                               |
| `celestial/` | `sun.py`          | True Sun longitude (Ravisphuta)                           |
| `celestial/` | `moon.py`         | True Moon longitude (Candrasphuta)                        |
| `celestial/` | `planets.py`      | Star planets (Mars, Mercury, Jupiter, Venus, Saturn)      |
| `celestial/` | `anomalies.py`    | Manda and Sighra anomaly calculations                     |
| `geometry/`  | `geodesy.py`      | Declination, shadows, spherical astronomy                 |
| `calendar/`  | `calendar.py`     | Panchanga elements + regional variants + planetary Rashis |
| `eclipses/`  | `eclipses.py`     | Solar and lunar eclipse calculations                      |
| `geography/` | `location.py`     | Geographic locations and time adjustments                 |
| `astrology/` | `lagna.py`        | Ascendant (Lagna) and house cusp calculations             |

</details>

<details>
<summary><b>Detailed Accuracy Analysis</b></summary>

### Measurement Methods

**How were these values calculated?**

All Surya Siddhanta values are derived from the **Mahayuga cycle** (4,320,000 solar years = 1,577,917,828 civil days):

- **Synodic Month:** 1,603,000,080 tithis ÷ civil days = 29.530589 days
- **Sidereal Month:** 57,753,336 Moon revolutions = 27.321661 days
- **Anomalistic Month:** 488,203 apogee revolutions = 27.554551 days
- **Draconic Month:** 232,238 node revolutions = 27.212220 days
- **Planetary Periods:** Direct revolution counts per Mahayuga

This systematic approach allowed ancient astronomers to achieve sub-second precision through centuries of observation.

### The Precession Challenge

**Why the tropical year difference?**

The Surya-Siddhanta uses a **sidereal (star-based) reference frame** rather than tropical (equinox-based):

- **Sidereal Year:** Earth's orbit relative to fixed stars (365.258756 days)
- **Tropical Year:** Equinox to equinox (365.242199 days)
- **Difference:** 20 minutes 24 seconds per year → ~1 day drift every 72 years

**Impact over time:**

- In 500 CE: Vernal equinox at Ashvini nakshatra
- By 2024 CE: Shifted to Uttara Bhadrapada/Revati (~21 days drift)

**Trade-offs:**

- ✅ Planetary and stellar positions accurate for millennia
- ❌ Calendar drifts relative to seasons

Modern solutions like the Indian National Calendar (1957) use tropical years for seasonal accuracy while traditional Panchanga maintains sidereal reference for religious and astrological continuity.

### Why These Values Matter

The exceptional accuracy of lunar periods enabled:

- **Eclipse prediction** with remarkable reliability (Saros cycle: 6585.32 days, exact match)
- **Panchanga calculations** for religious observances
- **Agricultural planning** based on lunar phases
- **Navigation** using celestial references

The text's methodology remained authoritative for over 1500 years, demonstrating the sophistication of ancient Indian mathematical astronomy.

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

Contributions welcome! Key areas:

- **Testing**: Add test cases for edge conditions
- **Calendar variants**: Implement regional systems (Tamil, Bengali, etc.)
- **Documentation**: Improve examples and explanations
- **Bug fixes**: Report and fix calculation errors

See [verse reference verification](#verse-reference-verification) below to understand source tracing.

<details>
<summary><b>Release Process</b></summary>

### Creating a Release

1. **Update version** in `src/surya_siddhanta/__init__.py`
2. **Update CHANGELOG.md** with changes
3. **Commit and tag:**
   ```bash
   git add src/surya_siddhanta/__init__.py CHANGELOG.md
   git commit -m "Bump version to 0.x.0"
   git tag -a v0.x.0 -m "Release version 0.x.0"
   git push origin main v0.x.0
   ```
4. **GitHub Actions** automatically runs tests, builds package, and creates release

**Versioning:** Follow [Semantic Versioning](https://semver.org/)

- MAJOR (X.0.0): Breaking API changes
- MINOR (0.X.0): New features, backward compatible
- PATCH (0.0.X): Bug fixes

</details>

## References & Acknowledgments

| Resource                   | Description                                                                                                                                |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **Surya Siddhanta**        | Translated by Rev. Ebenezer Burgess (1858) - [PDF](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf) |
| **The Calendars of India** | By Vinod K. Mishra - Integrated for era systems and regional variants                                                                      |
| **Sanskrit Terms**         | Traditional terminology preserved: Ahargana, Jya, Kranti, Panchanga, Rashi, Lagna                                                          |

**Credits:**

- Rev. Ebenezer Burgess for the English translation (1858)
- Claude Sonnet 4 and GLM-4.7 for code generation assistance
- Classical Astrologer website for hosting the source PDF
- The ancient rishis (sages) who composed the original Surya Siddhanta

## License

This project is open source. The Surya Siddhanta text and its 1858 English translation are in the public domain.

---

<div align="center">

**Note**: This implementation faithfully follows ancient astronomical calculations. While carefully verified against source texts, users should validate results for critical applications. Contributions to improve accuracy are welcome.

_Preserving ancient astronomical wisdom through modern code_

</div>
