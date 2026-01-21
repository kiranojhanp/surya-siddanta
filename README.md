<div align="center">

# 🌞 Surya Siddhanta - Python Implementation

### A faithful Python implementation of the ancient Indian astronomical text

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-Public%20Domain-green.svg)](LICENSE)
[![CI](https://github.com/kiranojhanp/surya-siddanta/actions/workflows/ci.yml/badge.svg)](https://github.com/kiranojhanp/surya-siddanta/actions/workflows/ci.yml)
[![Release](https://github.com/kiranojhanp/surya-siddanta/actions/workflows/release.yml/badge.svg)](https://github.com/kiranojhanp/surya-siddanta/actions/workflows/release.yml)

[Features](#features) •
[Installation](#installation) •
[Usage](#usage) •
[Documentation](#verse-reference-verification) •
[Contributing](#contributing)

</div>

---

## Background

This project implements astronomical calculations from the **Surya Siddhanta**, one of the oldest and most influential texts in Indian astronomy. The implementation is based on the English translation by Rev. Ebenezer Burgess (1858).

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

3. **Code Generation**: Fed the extracted text to LLMs (Claude Sonnet 4 and GLM-4.7) which converted the Sanskrit astronomical formulas and procedures into Python code

The resulting `surya_siddhanta.txt` file (included in this repository) served as the reference for implementing all astronomical calculations.

## Features

This implementation covers the major topics from the Surya Siddhanta:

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

</td>
</tr>
</table>

## Installation

```bash
pip install -e .
```

## Usage

```python
from surya_siddhanta.time import gregorian_to_jdn, days_since_kali
from surya_siddhanta.sun import true_longitude_sun
from surya_siddhanta.moon import true_longitude_moon
from surya_siddhanta.calendar import get_tithi, get_nakshatra

# Calculate for a specific date
jdn = gregorian_to_jdn(2024, 1, 15)
ahargana = days_since_kali(jdn)

# Get celestial positions
sun_long = true_longitude_sun(ahargana)
moon_long = true_longitude_moon(ahargana)

# Get calendar elements
tithi = get_tithi(ahargana)
nakshatra = get_nakshatra(ahargana)

print(f"Sun: {sun_long:.2f}°")
print(f"Moon: {moon_long:.2f}°")
print(f"Tithi: {tithi:.1f}")
print(f"Nakshatra: {nakshatra:.1f}")
```

## Testing

### Comprehensive Test Suite

The project includes a rigorous test suite that compares Surya Siddhanta calculations against modern astronomical ephemeris data using the **skyfield** library.

```bash
# Install test dependencies
pip install -r requirements-test.txt

# Run comprehensive tests
pytest tests/test_comprehensive.py -v

# Run with coverage
pytest tests/test_comprehensive.py -v --cov=src/surya_siddhanta --cov-report=html

# Run only specific test categories
pytest tests/test_comprehensive.py::TestTrigonometryAccuracy -v
pytest tests/test_comprehensive.py::TestSolarPositionAccuracy -v
pytest tests/test_comprehensive.py::TestLunarPositionAccuracy -v
```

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

```mermaid
%%{init: {'theme':'dark'}}%%
graph TD
    A[surya_siddhanta] --> B[constants.py]
    A --> C[time.py]
    A --> D[sine_table.py]
    A --> E[mean_motions.py]
    A --> F[Celestial Bodies]
    A --> G[Calculations]
    A --> H[Calendar]

    F --> F1[sun.py]
    F --> F2[moon.py]
    F --> F3[planets.py]

    G --> G1[anomalies.py]
    G --> G2[eclipses.py]
    G --> G3[geodesy.py]

    H --> H1[calendar.py]

    A --> I[Utilities]
    I --> I1[angles.py]
    I --> I2[utils.py]
```

<details>
<summary><b>Detailed Module Descriptions</b></summary>

| Module            | Description                                          |
| ----------------- | ---------------------------------------------------- |
| `__init__.py`     | Public API                                           |
| `constants.py`    | Fundamental constants from the text                  |
| `time.py`         | Time cycles and Ahargana                             |
| `sine_table.py`   | 24-point sine table with interpolation               |
| `mean_motions.py` | Mean longitude calculations                          |
| `sun.py`          | True Sun longitude (Ravisphuta)                      |
| `moon.py`         | True Moon longitude (Candrasphuta)                   |
| `planets.py`      | Star planets (Mars, Mercury, Jupiter, Venus, Saturn) |
| `anomalies.py`    | Manda and Sighra anomaly calculations                |
| `eclipses.py`     | Solar and lunar eclipse calculations                 |
| `geodesy.py`      | Declination, shadows, spherical astronomy            |
| `calendar.py`     | Panchanga elements (Tithi, Nakshatra, Yoga, Karana)  |
| `angles.py`       | Angle conversion utilities                           |
| `utils.py`        | Helper functions                                     |

</details>

## Verse Reference Verification

All code comments include references to specific chapters and verses from the Surya Siddhanta in the format `[Ch. X, v.Y]` (e.g., `[Ch. II, v.34]`). This allows tracing each calculation back to its source in the text.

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

## Next Steps

```mermaid
%%{init: {'theme':'dark'}}%%
gantt
    title Development Roadmap (Post-Conversion)
    dateFormat YYYY-MM-DD
    axisFormat %b %Y

    section Testing
    Unit Tests               :a1, 2026-01-20, 14d
    Historical Verification  :a2, after a1, 21d
    Cross-validation         :a3, after a2, 14d

    section Calendar Systems
    Vikram Samvat            :b1, 2026-03-01, 21d
    Regional Variants        :b2, after b1, 30d

    section Enhancement
    Documentation            :c1, 2026-01-20, 90d
    Performance Optimization :c2, 2026-04-15, 14d
    Extended Features        :c3, 2026-05-01, 30d
```

### 1. Rigorous Testing

- [ ] **Historical event verification**: Test against known astronomical events (eclipses, planetary positions) with documented dates
- [ ] **Cross-validation**: Compare outputs with other Panchanga implementations
- [ ] **Edge case testing**: Test extreme dates, boundary conditions, and special cases
- [ ] **Unit tests**: Create comprehensive test suite for all modules

### 2. Hindu Calendar Generation

Implement complete calendar generation for:

| Calendar               | Type             | Region            |
| ---------------------- | ---------------- | ----------------- |
| **Vikram Samvat**      | Lunar-Solar      | Traditional Hindu |
| **Shaka Samvat**       | Lunar-Solar      | Indian National   |
| **Tamil Calendar**     | Solar            | Tamil Nadu        |
| **Bengali Calendar**   | Solar            | West Bengal       |
| **Malayalam Calendar** | Solar (Sidereal) | Kerala            |

- Regional variations and local time adjustments

### 3. Documentation Enhancement

- [ ] Add examples for each calendar system
- [ ] Document differences between various calendar traditions
- [ ] Create API documentation
- [ ] Add visualization tools for celestial positions

### 4. Performance Optimization

- [ ] Optimize iterative calculations
- [ ] Add caching for frequently used values
- [ ] Profile and improve bottlenecks

### 5. Extended Features

- [ ] Planetary latitudes (deviation from ecliptic)
- [ ] More detailed eclipse calculations
- [ ] Rise/set times for celestial bodies
- [ ] Muhurta (auspicious time) calculations
- [ ] Hora (planetary hours)

## Contributing

Contributions are welcome! Areas where help is needed:

```mermaid
%%{init: {'theme':'dark'}}%%
graph LR
    A[Contribute] --> B[Verse Verification]
    A --> C[Testing]
    A --> D[Calendar Systems]
    A --> E[Documentation]
    A --> F[Bug Fixes]

    B --> B1[Verify unverified references]
    C --> C1[Add test cases]
    D --> D1[Implement variants]
    E --> E1[Improve docs & examples]
    F --> F1[Report & fix errors]
```

1. **Verse verification**: Help verify the "Needs Verification" references against the source text
2. **Testing**: Add test cases for astronomical calculations
3. **Calendar systems**: Implement additional Hindu calendar variants
4. **Documentation**: Improve documentation and examples
5. **Bug fixes**: Report and fix calculation errors

## References

| Resource           | Description                                                 | Link                                                                                          |
| ------------------ | ----------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| **Primary Source** | Surya Siddhanta, translated by Rev. Ebenezer Burgess (1858) | [PDF](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf) |
| **Sanskrit Terms** | Traditional terminology preserved where appropriate         | Ahargana, Jya, Kranti, Panchanga, etc.                                                        |

## License

This project is open source. The original Surya Siddhanta text is in the public domain, being an ancient Sanskrit text. The English translation by Rev. Ebenezer Burgess (1858) is also in the public domain.

## Acknowledgments

- **Rev. Ebenezer Burgess** for the English translation (1858)
- **Claude Sonnet 4 and GLM-4.7** for assistance in code generation
- **Classical Astrologer website** for hosting the PDF
- **The ancient rishis (sages)** who composed the original Surya Siddhanta

---

<div align="center">

**Note**: This is an ongoing project to faithfully implement ancient astronomical calculations. While great care has been taken to follow the source text accurately, users should verify results for critical applications. Contributions to improve accuracy are highly appreciated.

Made with care for preserving ancient astronomical wisdom

</div>
