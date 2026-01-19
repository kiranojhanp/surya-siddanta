"""
Surya-Siddhanta Anomaly Calculations
======================================

Implements Manda and Sighra anomaly (Kendra) calculations.
Chapter II: Equations of apsis and conjunction.
"""

from .mean_motions import mean_longitude, Body
from .constants import (
    APOGEE_SUN,
    APOGEE_MARS,
    APOGEE_MERCURY,
    APOGEE_JUPITER,
    APOGEE_VENUS,
    APOGEE_SATURN,
)


def get_manda_kendra(body: Body, ahargana: float) -> float:
    """
    Calculate Manda Kendra (anomaly from apsis).
    Chapter II, Verse 29:
    Kendra = Mean Longitude - Apogee Longitude

    Returns anomaly in degrees [0, 360).
    """
    mean_pos = mean_longitude(body, ahargana)

    # Get apogee for this body
    apogees = {
        Body.SUN: APOGEE_SUN,
        Body.MOON: mean_longitude(Body.MOON_APSIS, ahargana),  # Moon's apogee moves
        Body.MARS: APOGEE_MARS,
        Body.MERCURY: APOGEE_MERCURY,
        Body.JUPITER: APOGEE_JUPITER,
        Body.VENUS: APOGEE_VENUS,
        Body.SATURN: APOGEE_SATURN,
    }

    apogee = apogees.get(body, 0.0)

    kendra = (mean_pos - apogee) % 360.0
    return kendra


def get_sighra_kendra(body: Body, ahargana: float) -> float:
    """
    Calculate Sighra Kendra (anomaly from conjunction).
    Chapter II, Verse 40:

    For outer planets (Mars, Jupiter, Saturn):
    Kendra = Sighra (Mean Sun) - Planet Longitude

    For inner planets (Mercury, Venus):
    Kendra = Sighra (Own Revolution) - Planet Longitude
    Note: Planet longitude here is the Manda-corrected longitude.
    """
    # Get sighra source
    if body in [Body.MARS, Body.JUPITER, Body.SATURN]:
        # Outer planets: Sighra is Mean Sun
        sighra_pos = mean_longitude(Body.SUN, ahargana)
    elif body in [Body.MERCURY, Body.VENUS]:
        # Inner planets: Sighra is their own revolution
        sighra_pos = mean_longitude(body, ahargana)
    else:
        return 0.0

    # For Kendra calculation, we need the Mandasphuta (manda-corrected) longitude
    # This is calculated in planets.py's 4-step process
    # For now, return anomaly from mean position
    from .planets import true_longitude_planet

    planet_pos = true_longitude_planet(body, ahargana)

    kendra = (sighra_pos - planet_pos) % 360.0
    return kendra


def get_node_kendra(body: Body, ahargana: float) -> float:
    """
    Calculate Node Kendra (anomaly from node).
    Chapter II, Verse 56:
    Kendra = Planet Longitude - Node Longitude

    Used for latitude corrections of planets.
    """
    from .planets import true_longitude_planet
    from .constants import (
        NODE_MARS,
        NODE_MERCURY,
        NODE_JUPITER,
        NODE_VENUS,
        NODE_SATURN,
    )

    planet_pos = true_longitude_planet(body, ahargana)

    nodes = {
        Body.MARS: NODE_MARS,
        Body.MERCURY: NODE_MERCURY,
        Body.JUPITER: NODE_JUPITER,
        Body.VENUS: NODE_VENUS,
        Body.SATURN: NODE_SATURN,
    }

    node = nodes.get(body, 0.0)

    kendra = (planet_pos - node) % 360.0
    return kendra
