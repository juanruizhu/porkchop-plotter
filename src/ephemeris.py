"""
ephemeris.py

Provides heliocentric position and velocity vectors for Earth and Mars
at a given time, in km and km/s.

Primary source: JPL DE421 ephemeris via Skyfield (downloaded
automatically on first use, needs internet access). Falls back to a
simple circular-orbit approximation if the ephemeris kernel can't be
loaded, so the rest of the pipeline never blocks on network access.
"""

from datetime import datetime, timezone

import numpy as np

AU_KM = 149597870.7
MU_SUN = 1.32712440018e11  # km^3/s^2

FALLBACK_ELEMENTS = {
    "earth": {"a_au": 1.000000, "period_days": 365.256, "L0_deg": 100.46435},
    "mars": {"a_au": 1.523679, "period_days": 686.980, "L0_deg": 355.45332},
}

J2000 = datetime(2000, 1, 1, 12, 0, 0, tzinfo=timezone.utc)


def _fallback_position_velocity(body: str, when: datetime):
    """Coarse circular, coplanar orbit approximation (fallback only)."""
    el = FALLBACK_ELEMENTS[body]
    a_km = el["a_au"] * AU_KM
    period_s = el["period_days"] * 86400
    n = 2 * np.pi / period_s

    dt_s = (when - J2000).total_seconds()
    M = np.radians(el["L0_deg"]) + n * dt_s

    r = np.array([a_km * np.cos(M), a_km * np.sin(M), 0.0])
    v_mag = np.sqrt(MU_SUN / a_km)
    v = np.array([-v_mag * np.sin(M), v_mag * np.cos(M), 0.0])
    return r, v


def get_state(body: str, when: datetime, ephemeris=None):
    """
    Returns (position_km, velocity_km_s) for 'earth' or 'mars' at the
    given UTC datetime.
    """
    if ephemeris is not None:
        from skyfield.api import load

        ts = load.timescale()
        t = ts.from_datetime(when)
        target_key = "mars barycenter" if body == "mars" else "earth"
        vector = ephemeris[target_key] - ephemeris["sun"]
        astrometric = vector.at(t)
        return np.array(astrometric.position.km), np.array(astrometric.velocity.km_per_s)

    return _fallback_position_velocity(body, when)


def try_load_ephemeris(filename: str = "de421.bsp"):
    """Attempts to load (downloading if needed) the DE421 kernel."""
    try:
        from skyfield.api import load

        eph = load(filename)
        print(f"[ephemeris] Loaded real JPL ephemeris ({filename}).")
        return eph
    except Exception as exc:
        print(f"[ephemeris] Could not load JPL ephemeris ({exc}).")
        print("[ephemeris] Falling back to approximate circular orbits.")
        return None
