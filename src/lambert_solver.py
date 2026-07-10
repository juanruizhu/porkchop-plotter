"""
lambert_solver.py

Thin wrapper around lamberthub to solve Lambert's problem for a
heliocentric transfer between two position vectors, given a time of
flight, and derive C3 (characteristic energy) and total delta-v.
"""

import numpy as np
from lamberthub import izzo2015

MU_SUN = 1.32712440018e11  # km^3/s^2


def solve_transfer(r1, v1_body, r2, v2_body, tof_s):
    """
    Uses Izzo's (2015) algorithm, the one most mission-design tools
    default to for broad date-grid sweeps, for its numerical
    robustness.
    """
    v1_transfer, v2_transfer = izzo2015(
        MU_SUN, r1, r2, tof_s, M=0, prograde=True, low_path=True
    )

    departure_dv_vec = np.array(v1_transfer) - v1_body
    arrival_dv_vec = v2_body - np.array(v2_transfer)

    departure_dv = np.linalg.norm(departure_dv_vec)
    arrival_dv = np.linalg.norm(arrival_dv_vec)

    return {
        "v1_transfer": v1_transfer,
        "v2_transfer": v2_transfer,
        "c3_km2_s2": departure_dv ** 2,
        "departure_dv_km_s": departure_dv,
        "arrival_dv_km_s": arrival_dv,
        "total_dv_km_s": departure_dv + arrival_dv,
    }
