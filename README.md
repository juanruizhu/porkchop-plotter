# Earth-Mars Porkchop Plot Generator

A tool for generating porkchop plots — the classic departure-date vs.
arrival-date contour maps used in interplanetary mission design to
identify efficient launch windows.

## Why this matters

Choosing when to launch an interplanetary mission is one of the first
and most consequential decisions in mission design: the relative
geometry of Earth and the target planet changes continuously, and the
energy required to get there varies enormously depending on the chosen
departure and arrival dates. Porkchop plots are the standard tool used
to visualize this trade space and pick a launch window — this project
reproduces that workflow from first principles: real planetary
ephemerides, a Lambert's problem solver, and a swept grid of transfer
trajectories.

## What it does

1. **Obtains heliocentric state vectors** for Earth and Mars at
   arbitrary dates, using the JPL DE421 ephemeris via Skyfield (falls
   back to an approximate circular-orbit model if unavailable).
2. **Solves Lambert's problem** for each departure/arrival date pair,
   using [`lamberthub`](https://github.com/jorgepiloto/lamberthub)
   (Izzo's 2015 algorithm), to find the transfer orbit connecting
   Earth's position at departure to Mars's position at arrival.
3. **Derives C3 (characteristic energy)** and total delta-v for each
   pair — the standard metric launch providers use to specify mission
   injection energy requirements.
4. **Sweeps a full grid** of departure × arrival dates and plots a
   line-contour porkchop map: solid contour lines for C3, dashed
   contour lines for time of flight, and a marker at the minimum-C3
   combination found.

## Example output
Sweeping departures 2028-01-01 + 600d, arrivals 2028-06-01 + 700d, step 3d...
Plot saved to output/porkchop_plot.png
Best departure/arrival combination found in this window:
Depart: 2029-01-04   Arrive: 2029-09-21
Minimum C3: 8.67 km^2/s^2  (~2.94 km/s hyperbolic excess speed)

![Porkchop plot example](output/porkchop_plot.png)

**Why this window?** Efficient Earth-Mars transfer windows recur
roughly every 26 months (Mars's ~780-day synodic period with Earth).
The window found here (departure early 2029) is the real next one
after the well-known late-2026 window — an earlier version of this
analysis swept all of 2027 and correctly found no efficient minimum
there, confirming the synodic-period spacing.

## Getting started

```bash
pip install -r requirements.txt
python main.py
```

The first run downloads the DE421 ephemeris kernel (~17 MB) via
Skyfield (cached locally afterward). Configuration lives at the top of
`main.py`.

**A note on grid resolution:** the date step (`STEP_DAYS`) matters more
than it might seem. Early versions of this project used a coarser step
(14 days) and produced jagged, disconnected artifacts in the contour
plot — particularly near the Type I/Type II transfer-angle boundary
(where the Earth-Mars transfer angle crosses 180°), where the C3 field
changes very quickly over a short date range. The fix was simply a
finer grid (`STEP_DAYS=3`), not a different Lambert solver or any
post-hoc data filtering — both of those were tried first and didn't
address the actual cause.

## Project structure
porkchop-plotter/
├── main.py                  # Orchestrates the full pipeline
├── requirements.txt
├── src/
│   ├── ephemeris.py          # Heliocentric state vectors (real ephemeris + fallback)
│   ├── lambert_solver.py      # Lambert's problem wrapper -> C3 / delta-v
│   ├── porkchop.py           # Departure x arrival date grid sweep
│   └── plot_porkchop.py       # Porkchop line-contour plot rendering
└── output/
└── porkchop_plot.png      # Generated plot (created on run)

## Design notes

- **Lambert's problem, not a full trajectory optimizer.** For each
  departure/arrival pair, Lambert's problem gives the unique conic
  transfer orbit connecting the two positions in the given time of
  flight.
- **C3, not just delta-v.** C3 (km²/s²) is the metric launch vehicle
  providers actually publish performance curves against.
- **Ephemeris with a graceful fallback.** Falls back to an approximate
  circular orbit model if the real JPL kernel is unavailable — useful
  for demos, but not accurate enough for real mission design.
- **Grid resolution over post-processing.** Diagnosing the plot
  artifacts properly (rather than patching around a guessed cause)
  meant testing one variable at a time: solver choice first (no
  effect), then an outlier filter (wrong tool — it deleted legitimate
  low-C3 data because a relative threshold breaks down near small
  values), then grid resolution (the actual cause). Fixing the root
  cause made the extra filtering and smoothing code unnecessary.

## Roadmap / what I'd add with more time

- Add a second plot for arrival hyperbolic excess speed.
- Support arbitrary planet pairs instead of hardcoding Earth → Mars.
- Command-line arguments instead of hardcoded configuration in `main.py`.

## Requirements

- Python 3.10+
- `skyfield`, `lamberthub`, `numpy`, `matplotlib` (see `requirements.txt`)
