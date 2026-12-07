<div align="center">

# 🌞 Surya Siddhanta

### Ancient Indian astronomy, in Python

A practical Python implementation of the *Surya Siddhanta* — mean motions, true planetary positions, eclipses, and Panchanga calculations — based on the 1858 English translation by Rev. Ebenezer Burgess.

[Quick start](#quick-start) • [Features](#what-you-can-do) • [Accuracy](#accuracy) • [Testing](#testing)

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-Public%20Domain-green.svg)](#license)
[![CI](https://github.com/kiranojhanp/surya-siddanta/actions/workflows/ci.yml/badge.svg)](https://github.com/kiranojhanp/surya-siddanta/actions/workflows/ci.yml)

</div>

---

## What is this?

The *Surya Siddhanta* is one of the foundational texts of Indian astronomy. This library turns its procedures into readable Python: planetary mean motions, the text's 24-value sine table, epicyclic corrections, eclipse geometry, and the five limbs of the Panchanga.

It is a faithful implementation of the text's models, not a modern ephemeris. Results are useful for historical research, education, and traditional calendar work. For modern astronomical precision, use an ephemeris library.

## Quick start

```bash
# pip
pip install -e .

# or uv
uv pip install -e .
```

```python
from surya_siddhanta.time.conversions import gregorian_to_jdn, days_since_kali
from surya_siddhanta.calendar.calendar import get_tithi, get_nakshatra

jdn = gregorian_to_jdn(2024, 1, 15)
ahargana = days_since_kali(jdn)

tithi = get_tithi(ahargana)
nakshatra_number, nakshatra_name = get_nakshatra(ahargana)

print(f"Tithi: {tithi:.1f}")
print(f"Nakshatra: {nakshatra_name}")
```

More examples live in [`examples/`](examples/), including a complete Panchanga report:

```bash
python examples/complete_panchanga.py
```

## What you can do

- **Time and mean motions** — Mahayuga cycles, Ahargana, mean longitudes, daily motion.
- **Trigonometry** — the text's 24-value sine table with interpolation and Jya/Kojya helpers.
- **Celestial positions** — Sun, Moon, and the five visible planets with Manda and Sighra corrections.
- **Spherical astronomy** — declination, right ascension, ascensional difference, gnomon shadows, and day length.
- **Eclipses** — lunar and solar eclipse geometry, parallax, obscuration, and duration.
- **Panchanga** — tithi, nakshatra, yoga, karana, solar months, seasons, and Adhimasa.
- **Calendars and regions** — Kali/Vikram/Shaka eras, Amanta/Purnimanta months, and planetary Rashis.
- **Locations and Lagna** — timezone-aware locations, local time corrections, and ascendant calculations.

## Accuracy

The text's Mahayuga cycle gives these mean periods. Modern values are shown for comparison.

| Period | Surya Siddhanta | Modern | Difference |
|---|---:|---:|---:|
| Synodic month | 29.53058795 days | 29.530588 days | ~0.004 s |
| Sidereal month | 27.32167416 days | 27.321661 days | ~1.14 s |
| Anomalistic month | 27.55459990 days | 27.554550 days | ~4.31 s |
| Draconic month | 27.21224814 days | 27.212221 days | ~2.34 s |
| Sidereal year | 365.25875648 days | 365.256363 days | ~3.45 min |
| Mars | 686.99749 days | 686.98 days | ~25 min |
| Jupiter | 4332.32065 days | 4332.59 days | ~6.5 h |
| Saturn | 10765.77307 days | 10759.22 days | ~6.55 days |

A few notes:

- The text uses a **sidereal year**, not a tropical year. It does not define a tropical year, so comparing it to one is not a like-for-like accuracy check.
- The text does not use the **Saros cycle**. Its eclipse calculations follow its own methods.
- These are mean periods. True positions use the text's epicycle model and differ from modern ephemerides.

## How it is organized

| Package | What it does |
|---|---|
| `core/` | Constants, sine table, angle helpers |
| `time/` | Ahargana, eras, lunar periodicities |
| `celestial/` | Mean motions and true positions |
| `geometry/` | Declination, shadows, spherical astronomy |
| `calendar/` | Panchanga elements and regional calendars |
| `eclipses/` | Solar and lunar eclipse calculations |
| `geography/` | Locations and time adjustments |
| `astrology/` | Lagna and house cusps |

## Testing

```bash
uv pip install -e ".[test]"
pytest tests/ -q
```

The suite checks the text's model against known values and, where useful, modern ephemeris data. Accuracy tests are intentionally tolerant: the goal is to verify the historical model, not to match a modern ephemeris to the arcsecond.

## Source and verification

The implementation follows the 1858 Burgess translation. Verse-level citations appear throughout the code as `[Ch. X, v.Y]` comments. The scanned PDF was OCR'd into [`assets/surya_siddhanta.txt`](assets/surya_siddhanta.txt). Because OCR can misread digits, constants and table values are checked against the printed page images in [`assets/surya_siddhanta_english_ocr.pdf`](assets/surya_siddhanta_english_ocr.pdf). The apogee and node table checks live in [`tests/test_constants.py`](tests/test_constants.py).

- Source PDF: [Surya Siddhanta Translation](https://classicalastrologer.com/wp-content/uploads/2018/04/surya_siddhanta_english.pdf)
- Background reading: *The Calendars of India* by Vinod K. Mishra

## Contributing

Contributions are welcome. Good places to start:

- Add tests for edge cases.
- Improve regional calendar support.
- Verify more verse references against the printed text.
- Fix calculation or documentation errors.

## Credits

- Rev. Ebenezer Burgess for the 1858 English translation.
- Claude Sonnet 4 and GLM-4.7 for code generation assistance.
- The Classical Astrologer website for hosting the source PDF.

## License

This project is public domain. The *Surya Siddhanta* text and its 1858 English translation are in the public domain.

---

<div align="center">

Built for learning, historical research, and traditional calendar work.

</div>
