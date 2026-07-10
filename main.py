"""
main.py

Entry point: builds an Earth-to-Mars porkchop plot by sweeping
departure/arrival dates, solving Lambert's problem for each pair, and
plotting C3 and time-of-flight contours as a function of both dates.
"""

import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from ephemeris import try_load_ephemeris
from plot_porkchop import plot_porkchop
from porkchop import build_porkchop_grid

DEPARTURE_START = datetime(2028, 1, 1, tzinfo=timezone.utc)
DEPARTURE_WINDOW_DAYS = 600
ARRIVAL_START = datetime(2028, 6, 1, tzinfo=timezone.utc)
ARRIVAL_WINDOW_DAYS = 700
STEP_DAYS = 3
OUTPUT_DIR = "output"


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print("=== Earth-Mars Porkchop Plot Generator ===\n")

    ephemeris = try_load_ephemeris()

    print(f"\nSweeping departures {DEPARTURE_START.date()} + {DEPARTURE_WINDOW_DAYS}d, "
          f"arrivals {ARRIVAL_START.date()} + {ARRIVAL_WINDOW_DAYS}d, step {STEP_DAYS}d...\n")

    departure_dates, arrival_dates, c3_grid, dv_grid, tof_grid = build_porkchop_grid(
        DEPARTURE_START, DEPARTURE_WINDOW_DAYS,
        ARRIVAL_START, ARRIVAL_WINDOW_DAYS,
        step_days=STEP_DAYS, ephemeris=ephemeris,
    )

    output_path = os.path.join(OUTPUT_DIR, "porkchop_plot.png")
    best_dep, best_arr, best_c3 = plot_porkchop(departure_dates, arrival_dates, c3_grid, tof_grid, output_path)

    print(f"Plot saved to {output_path}\n")
    print(f"Best departure/arrival combination found in this window:")
    print(f"  Depart: {best_dep.date()}   Arrive: {best_arr.date()}")
    print(f"  Minimum C3: {best_c3:.2f} km^2/s^2  (~{best_c3 ** 0.5:.2f} km/s hyperbolic excess speed)")


if __name__ == "__main__":
    main()
