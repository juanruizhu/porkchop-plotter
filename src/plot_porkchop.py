"""
plot_porkchop.py

Renders the porkchop plot as a pure line-contour map: departure date
(x) vs arrival date (y), with C3 contour lines and time-of-flight
contour lines overlaid, plus a marker at the minimum-C3 combination.
"""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np


def plot_porkchop(departure_dates, arrival_dates, c3_grid, tof_grid,
                   output_path, max_c3=60, c3_levels=12, tof_levels=8):
    dep_nums = mdates.date2num(departure_dates)
    arr_nums = mdates.date2num(arrival_dates)

    fig, ax = plt.subplots(figsize=(11, 9))

    clipped_c3 = np.clip(c3_grid, 0, max_c3)
    levels_c3 = np.linspace(0, max_c3, c3_levels)
    c3_lines = ax.contour(dep_nums, arr_nums, clipped_c3, levels=levels_c3,
                           cmap="viridis", linewidths=1.2)
    ax.clabel(c3_lines, inline=True, fontsize=8, fmt="%.0f")

    valid_tof = tof_grid[~np.isnan(tof_grid)]
    if valid_tof.size:
        tof_min, tof_max = np.nanmin(tof_grid), np.nanmax(tof_grid)
        levels_tof = np.linspace(tof_min, tof_max, tof_levels)
        tof_lines = ax.contour(dep_nums, arr_nums, tof_grid, levels=levels_tof,
                                colors="gray", linestyles="dashed", linewidths=0.8)
        ax.clabel(tof_lines, inline=True, fontsize=7, fmt="%.0f d")

    min_idx = np.nanargmin(c3_grid)
    j_min, i_min = np.unravel_index(min_idx, c3_grid.shape)
    ax.plot(
        dep_nums[i_min], arr_nums[j_min], marker="o", color="red", markersize=12,
        markeredgecolor="black", markeredgewidth=1.0,
        label=f"Min C3 = {c3_grid[j_min, i_min]:.1f} km$^2$/s$^2$",
    )

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    ax.yaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    fig.autofmt_xdate()

    ax.set_xlabel("Departure date (Earth)")
    ax.set_ylabel("Arrival date (Mars)")
    ax.set_title("Earth to Mars porkchop plot\nSolid = C3 (km$^2$/s$^2$)   Dashed = time of flight (days)")
    ax.legend(loc="upper right")
    ax.grid(True, linestyle=":", alpha=0.3)

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)

    return departure_dates[i_min], arrival_dates[j_min], c3_grid[j_min, i_min]
