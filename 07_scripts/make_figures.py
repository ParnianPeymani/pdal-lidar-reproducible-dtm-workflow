#!/usr/bin/env python3
"""
make_figures.py  (Member 5)

Draws the comparison charts for the report from the result files.
Run from the project root after collect_results.py and idw_sweep.py:

    python 07_scripts/make_figures.py

Figures are saved in 06_figures/ (names start with fig5_). Labels are in English on purpose,
so the figures do not depend on a Persian font.
"""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from osgeo import gdal

gdal.UseExceptions()
os.makedirs("06_figures", exist_ok=True)

COLOR_A = "#4C72B0"
COLOR_B = "#DD8452"
NODATA = -9999.0


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


results = {row["pipeline"]: row for row in read_csv("05_logs/results_comparison.csv")}


# ---------------------------------------------------------------------------------
# Figure 1: number of points at each stage
# ---------------------------------------------------------------------------------
stages = ["After Crop\n(initial)", "After noise\nremoval", "Final\n(ground only)"]
values_a = [int(results["A"]["initial_points_after_crop"]),
            int(results["A"]["points_after_noise_removal"]),
            int(results["A"]["final_points_ground_only"])]
values_b = [int(results["B"]["initial_points_after_crop"]),
            int(results["B"]["points_after_noise_removal"]),
            int(results["B"]["final_points_ground_only"])]

x = np.arange(len(stages))
width = 0.36
fig, ax = plt.subplots(figsize=(7.5, 4.5))
bars_a = ax.bar(x - width / 2, values_a, width, label="Pipeline A (no noise removal)", color=COLOR_A)
bars_b = ax.bar(x + width / 2, values_b, width, label="Pipeline B (with noise removal)", color=COLOR_B)
for bars in (bars_a, bars_b):
    for bar in bars:
        ax.annotate(f"{int(bar.get_height()):,}", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    ha="center", va="bottom", fontsize=8)
ax.set_xticks(x)
ax.set_xticklabels(stages)
ax.set_ylabel("Number of points")
ax.set_ylim(0, max(values_a) * 1.15)
ax.set_title("Point count at each stage (300 m x 300 m crop)")
ax.legend(loc="upper right", fontsize=8)
fig.tight_layout()
fig.savefig("06_figures/fig5_points_by_stage.png", dpi=200)
plt.close(fig)


# ---------------------------------------------------------------------------------
# Figure 2: runtime of stage 1 (individual runs and mean), per machine
# ---------------------------------------------------------------------------------
runtime_rows = read_csv("05_logs/runtime_by_machine.csv")
stage1 = [r for r in runtime_rows if r["step"] in ("pipeline_A", "pipeline_B")]
machines = sorted(set(r["machine"] for r in stage1))

fig, ax = plt.subplots(figsize=(7.5, 4.5))
group_width = 0.8
bar_width = group_width / 2
for m_index, machine in enumerate(machines):
    for p_index, letter in enumerate(["A", "B"]):
        row = [r for r in stage1 if r["machine"] == machine and r["pipeline"] == letter][0]
        runs = [float(t) for t in row["runs_s"].split("/")]
        position = m_index + (p_index - 0.5) * bar_width
        ax.bar(position, float(row["mean_s"]), bar_width * 0.95,
               color=COLOR_A if letter == "A" else COLOR_B,
               label=f"Pipeline {letter}" if m_index == 0 else None)
        ax.scatter([position] * len(runs), runs, color="black", s=12, zorder=3)
        ax.annotate(f'mean {float(row["mean_s"]):.1f} s', (position, max(runs)),
                    ha="center", va="bottom", fontsize=8, xytext=(0, 6), textcoords="offset points")
ax.set_xticks(range(len(machines)))
ax.set_xticklabels([f"{m[:28]}...\n({stage1[0]['n_runs']} runs)" if len(m) > 28 else m for m in machines], fontsize=8)
ax.set_ylabel("Runtime of stage 1 (s)")
ax.set_ylim(0, 23)
ax.set_title("Runtime: Crop to ground LAZ (bars = mean, dots = single runs)")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig("06_figures/fig5_runtime_stage1.png", dpi=200)
plt.close(fig)


# ---------------------------------------------------------------------------------
# Figure 3: NoData percentage against IDW radius and window_size (evidence for writers.gdal)
# ---------------------------------------------------------------------------------
sweep = read_csv("05_logs/param_tests/idw_nodata_sweep.csv")
fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
chosen = {"1.0": (1.5, 3), "0.5": (1.0, 3)}   # values used by Members 3 and 4: (radius, window_size)
for ax, resolution in zip(axes, ["1.0", "0.5"]):
    for window, style in zip(["0", "3", "6"], ["o-", "s-", "^-"]):
        points = [(float(r["idw_radius_m"]), float(r["nodata_pct"])) for r in sweep
                  if r["resolution_m"] == resolution and r["window_size_cells"] == window]
        points.sort()
        ax.plot([p[0] for p in points], [p[1] for p in points], style, label=f"window_size = {window} cells")
    radius_used, window_used = chosen[resolution]
    used = [float(r["nodata_pct"]) for r in sweep
            if r["resolution_m"] == resolution and float(r["idw_radius_m"]) == radius_used
            and r["window_size_cells"] == str(window_used)][0]
    ax.scatter([radius_used], [used], s=160, facecolors="none", edgecolors="red", linewidths=2,
               label="value used in project", zorder=4)
    ax.set_title(f"DTM resolution {resolution} m")
    ax.set_xlabel("IDW radius (m)")
    ax.grid(alpha=0.3)
axes[0].set_ylabel("NoData cells (%)")
axes[0].legend(fontsize=7)
fig.suptitle("NoData share of the DTM of Pipeline A against interpolation parameters", fontsize=10)
fig.tight_layout()
fig.savefig("06_figures/fig5_nodata_idw_sweep.png", dpi=200)
plt.close(fig)


# ---------------------------------------------------------------------------------
# Figure 4: how large are the A-B differences? (share of cells in classes of |B - A|)
# ---------------------------------------------------------------------------------
def abs_difference(resolution):
    ds_a = gdal.Open(f"04_dtm/pipeline_A_dtm_{resolution}.tif")
    ds_b = gdal.Open(f"04_dtm/pipeline_B_dtm_{resolution}.tif")
    a = ds_a.GetRasterBand(1).ReadAsArray().astype("float64")
    b = ds_b.GetRasterBand(1).ReadAsArray().astype("float64")
    both = (a != NODATA) & (b != NODATA)
    return np.abs((b - a)[both])


class_names = ["= 0", "0 to 0.1 m", "0.1 to 0.5 m", "> 0.5 m"]
fig, ax = plt.subplots(figsize=(7.5, 4.5))
width = 0.36
for index, (resolution, label, color) in enumerate([("1m", "1 m DTM", COLOR_A), ("50cm", "0.5 m DTM", COLOR_B)]):
    d = abs_difference(resolution)
    shares = [100.0 * (d == 0).mean(),
              100.0 * ((d > 0) & (d <= 0.1)).mean(),
              100.0 * ((d > 0.1) & (d <= 0.5)).mean(),
              100.0 * (d > 0.5).mean()]
    positions = np.arange(len(class_names)) + (index - 0.5) * width
    bars = ax.bar(positions, shares, width, label=f"{label} (n = {d.size:,})", color=color)
    for bar, share in zip(bars, shares):
        ax.annotate(f"{share:.2f}%", (bar.get_x() + bar.get_width() / 2, share), ha="center", va="bottom", fontsize=8)
ax.set_yscale("log")
ax.set_ylim(0.05, 300)
ax.set_xticks(np.arange(len(class_names)))
ax.set_xticklabels(class_names)
ax.set_xlabel("|DTM B - DTM A|")
ax.set_ylabel("Share of cells valid in both DTMs (%, log scale)")
ax.set_title("Size of the differences between the two DTMs")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig("06_figures/fig5_diff_classes.png", dpi=200)
plt.close(fig)

print("figures written:", sorted(f for f in os.listdir("06_figures") if f.startswith("fig5_")))
