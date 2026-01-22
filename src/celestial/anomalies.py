"""
Surya-Siddhanta Anomaly Calculations
======================================

Implements Manda and Sighra anomaly (Kendra) calculations.
[Ch. II] These anomalies determine the magnitude of corrections applied to mean positions.
"""

from .mean_motions import mean_longitude, Body
from ..core.constants import (
    APOGEE_SUN,
    APOGEE_MARS,
    APOGEE_MERCURY,
    APOGEE_JUPITER,
    APOGEE_VENUS,
    APOGEE_SATURN,
)


def get_manda_kendra(body: Body, ahargana: float) -> float:
    """
    Calculate Manda Kendra (anomaly from apsis/apogee).

    [Ch. II, v.29] The Manda Kendra is the angular distance between the body's
    mean longitude and its apogee. This anomaly determines the magnitude of the
    Manda (slow epicycle) correction.

    Formula: Kendra = Mean Longitude - Apogee Longitude

    For the Moon, the apogee itself is moving (completing one revolution every
    ~9 years), so its position must be calculated dynamically. For other bodies,
    the apogee moves very slowly and can be treated as fixed for centuries.

    Args:
        body: The celestial body
        ahargana: Days since Kali Yuga epoch

    Returns:
        Anomaly in degrees [0, 360)
    """
    mean_pos = mean_longitude(body, ahargana)

    # [Ch. I, v.35] Map each body to its apogee
    # Moon's apogee moves prograde (forward), others are nearly fixed
    apogees = {
        Body.SUN: APOGEE_SUN,
        Body.MOON: mean_longitude(Body.MOON_APSIS, ahargana),  # Moving apogee
        Body.MARS: APOGEE_MARS,
        Body.MERCURY: APOGEE_MERCURY,
        Body.JUPITER: APOGEE_JUPITER,
        Body.VENUS: APOGEE_VENUS,
        Body.SATURN: APOGEE_SATURN,
    }

    apogee = apogees.get(body, 0.0)

    # [Ch. II, v.29] Calculate anomaly
    kendra = (mean_pos - apogee) % 360.0
    return kendra


def get_sighra_kendra(body: Body, ahargana: float) -> float:
    """
    Calculate Sighra Kendra (anomaly from conjunction point).

    [Ch. II, v.40] The Sighra Kendra represents the angular distance between
    the Sighra point and the planet's longitude. This determines the magnitude
    of the Sighra (fast epicycle) correction.

    The Sighra point varies by planet type:
    - Outer planets (Mars, Jupiter, Saturn): Sighra = Mean Sun position
      This represents Earth's orbital motion relative to the planet
    - Inner planets (Mercury, Venus): Sighra = Planet's own mean revolution
      This represents the planet's heliocentric motion around the Sun

    Formula: Kendra = Sighra Longitude - Planet Longitude

    Note: The planet longitude used should be the Manda-corrected position
    (Mandasphuta), not the raw mean position.

    Args:
        body: The planet (not applicable to Sun or Moon)
        ahargana: Days since Kali Yuga epoch

    Returns:
        Anomaly in degrees [0, 360)
    """
    # [Ch. II, v.40] Determine Sighra source based on planet type
    if body in [Body.MARS, Body.JUPITER, Body.SATURN]:
        # Outer planets: Sighra is Mean Sun
        # This models the apparent motion due to Earth's orbit
        sighra_pos = mean_longitude(Body.SUN, ahargana)
    elif body in [Body.MERCURY, Body.VENUS]:
        # Inner planets: Sighra is their own epicyclic revolution
        # This models their heliocentric motion around the Sun
        sighra_pos = mean_longitude(body, ahargana)
    else:
        # Sun and Moon don't have Sighra corrections
        return 0.0

    # [Ch. II, v.40] Get the planet's true longitude (after Manda correction)
    # The Sighra anomaly is calculated from the Mandasphuta, not mean position
    from .planets import true_longitude_planet

    planet_pos = true_longitude_planet(body, ahargana)

    # [Ch. II, v.40] Calculate Sighra Kendra
    kendra = (sighra_pos - planet_pos) % 360.0
    return kendra


def get_node_kendra(body: Body, ahargana: float) -> float:
    """
    Calculate Node Kendra (anomaly from ascending node).

    [Ch. II, v.56] The Node Kendra is the angular distance between the planet's
    longitude and its ascending node. This anomaly is used for calculating the
    planet's latitude (deviation from the ecliptic plane).

    Formula: Kendra = Planet Longitude - Node Longitude

    The ascending node is the point where the planet's orbital plane crosses
    the ecliptic plane while moving northward. The planet has maximum northern
    latitude 90° after the node, crosses the ecliptic again 180° after (descending
    node), and has maximum southern latitude 270° after the ascending node.

    Args:
        body: The planet (Mars, Mercury, Jupiter, Venus, or Saturn)
        ahargana: Days since Kali Yuga epoch

    Returns:
        Anomaly in degrees [0, 360)
    """
    from .planets import true_longitude_planet
    from ..core.constants import (
        NODE_MARS,
        NODE_MERCURY,
        NODE_JUPITER,
        NODE_VENUS,
        NODE_SATURN,
    )

    # [Ch. II, v.56] Get the planet's true longitude
    planet_pos = true_longitude_planet(body, ahargana)

    # [Ch. I, Table E] Map each planet to its ascending node position
    nodes = {
        Body.MARS: NODE_MARS,
        Body.MERCURY: NODE_MERCURY,
        Body.JUPITER: NODE_JUPITER,
        Body.VENUS: NODE_VENUS,
        Body.SATURN: NODE_SATURN,
    }

    node = nodes.get(body, 0.0)

    # [Ch. II, v.56] Calculate Node Kendra
    kendra = (planet_pos - node) % 360.0
    return kendra
