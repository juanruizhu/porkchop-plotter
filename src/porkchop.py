"""
porkchop.py

Sweeps departure and arrival dates over a grid, solving Lambert's
problem for each combination to build the data needed for a porkchop
plot (C3, delta-v, and time of flight as functions of departure/
arrival date).
"""

from datetime import datetime, timedelta

import numpy as np

from ephemeris import get_state
from lambert_solver import solve_transfer


def build_porkchop_grid(departure_start: datetime, departure_days: int,
                         arrival_start: datetime, arrival_days: int,
                         step_days: int = 5, ephemeris=None):
    departure_dates = [departure_start + timedelta(days=i) for i in range(0, departure_days, step_days)]
    arrival_dates = [arrival_start + timedelta(days=i) for i in range(0, arrival_days, step_days)]

    c3_grid = np.full((len(arrival_dates), len(departure_dates)), np.nan)
    dv_grid = np.full((len(arrival_dates), len(departure_dates)), np.nan)
    tof_grid = np.full((len(arrival_dates), len(departure_dates)), np.nan)

    for i, dep in enumerate(departure_dates):
        r1, v1 = get_state("earth", dep, ephemeris)
        for j, arr in enumerate(arrival_dates):
            tof_s = (arr - dep).total_seconds()
            if tof_s <= 0:
                continue
            tof_grid[j, i] = tof_s / 86400

            r2, v2 = get_state("mars", arr, ephemeris)
            try:
                result = solve_transfer(r1, v1, r2, v2, tof_s)
                c3_grid[j, i] = result["c3_km2_s2"]
                dv_grid[j, i] = result["total_dv_km_s"]
            except Exception:
                continue

    return departure_dates, arrival_dates, c3_grid, dv_grid, tof_grid
