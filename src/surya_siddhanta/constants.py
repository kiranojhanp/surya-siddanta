"""
Surya-Siddhanta Constants
=========================

Fundamental constants from the Surya-Siddhanta.
"""

# Time Cycles
DAYS_PER_MAHAYUGA = 1_577_917_828
YEARS_PER_MAHAYUGA = 4_320_000
DAYS_PER_YUGAPADA = (
    DAYS_PER_MAHAYUGA / 4
)  # Assuming equal division for mean motion calc base

# Revolutions per Mahayuga (4,320,000 solar years)
# From Chapter I and Table A
REV_SUN = 4_320_000
REV_MOON = 57_753_336
REV_MARS = 2_296_832
REV_MERCURY_SIGHRA = 17_937_060  # "Star planets" Mercury revolutions
REV_JUPITER = 364_220
REV_VENUS_SIGHRA = 7_022_376  # "Star planets" Venus revolutions
REV_SATURN = 146_568

REV_MOON_APSIS = 488_203
REV_MOON_NODE = 232_238  # Retrograde motion

# Apogee Longitudes (Chapter I, Table B - 499 AD)
APOGEE_SUN = 77.0 + 17.0 / 60.0  # 77deg 17'
APOGEE_MARS = 130.0 + 1.0 / 60.0  # 130deg 1'
APOGEE_MERCURY = 220.0 + 26.0 / 60.0
APOGEE_JUPITER = 171.0 + 16.0 / 60.0
APOGEE_VENUS = 79.0 + 49.0 / 60.0
APOGEE_SATURN = 236.0 + 37.0 / 60.0

# Node Longitudes (Chapter I, Table E - 499 AD)
NODE_MARS = 40.0 + 6.0 / 60.0  # 40deg 6'
NODE_MERCURY = 20.0 + 44.0 / 60.0
NODE_JUPITER = 79.0 + 41.0 / 60.0  # 79deg 41'
NODE_VENUS = 59.0 + 46.0 / 60.0  # 59deg 46'
NODE_SATURN = 100.0 + 26.0 / 60.0  # 100deg 26'

# Radius of the Sine Table (R)
RADIUS = 3438.0

# Obliquity of Ecliptic (Chapter II, Verse 59-60)
SINE_MAX_DECLINATION = 1397.0  # Sine of 24 degrees

# Eclipse Constants (Chapter IV, Verse 1)
DIAMETER_SUN_YOJANAS = 6500.0
DIAMETER_MOON_YOJANAS = 480.0
DIAMETER_EARTH_YOJANAS = 1600.0

# Orbit Constants (Chapter II)
# Moon's Mean Distance (yojanas)
MOON_MEAN_DISTANCE = 51570.0  # 64.47 earth radii
# Sun's Mean Distance (yojanas)
SUN_MEAN_DISTANCE = 689480.0  # 861.8 earth radii
# 1 arc minute = 15 yojanas at Moon's distance
YOJANAS_PER_ARCMIN_MOON = 15.0
