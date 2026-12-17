#!/usr/bin/env python3
"""
make_extra_figures.py  (Member 5)

Draws the figures the brief suggests that were still missing and computes the surface metrics used to compare the
DTM resolutions. Run from the project root inside the `lidar` environment (python-pdal, gdal, matplotlib, numpy):

    python 07_scripts/make_extra_figures.py

Outputs
    06_figures/fig5_noise_before_after.png      points removed by the noise filter (top view and side view)
    06_figures/fig5_ground_classification.png   SMRF classes of Pipeline A (top view)
    06_figures/fig5_ground_only.png             ground-only point cloud of Pipeline A, coloured by elevation
    06_figures/fig5_dtm_A_B_1m.png              DTM A and DTM B (1 m), NoData in white
    06_figures/fig5_resolution_comparison.png   hillshade of DTM A at 1 m and 0.5 m (same 60 m x 60 m window)
    05_logs/dtm_surface_metrics.csv             slope, roughness, edge cells per DTM
"""
import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pdal
from osgeo import gdal

gdal.UseExceptions()
NODATA = -9999.0


def read_points(path):
    """Read a LAS/LAZ file with PDAL and return X, Y, Z, Classification arrays."""
    pipeline = pdal.Pipeline(json.dumps({"pipeline": [path]}))
    pipeline.execute()
    points = pipeline.arrays[0]
    return (points["X"].copy(), points["Y"].copy(), points["Z"].copy(), points["Classification"].copy())


def point_keys(x, y, z, x0, y0, z0):
    """One integer per point (coordinates in cm), used to find which points of A are missing in B."""
    xi = np.rint((x - x0) * 100).astype(np.int64)
    yi = np.rint((y - y0) * 100).astype(np.int64)
    zi = np.rint((z - z0) * 100).astype(np.int64)
    return (xi * 40000 + yi) * 40000 + zi


# ------------------------------------------------------------------------------------------------
# point clouds
# ------------------------------------------------------------------------------------------------
ax_, ay_, az_, ac_ = read_points("03_processed/pipeline_A_classified.laz")
bx_, by_, bz_, bc_ = read_points("03_processed/pipeline_B_classified.laz")
x0, y0, z0 = ax_.min(), ay_.min(), az_.min()
keys_a = point_keys(ax_, ay_, az_, x0, y0, z0)
keys_b = point_keys(bx_, by_, bz_, x0, y0, z0)
removed = ~np.isin(keys_a, keys_b)
print("points removed by the noise filter:", int(removed.sum()))

# window of 100 m x 100 m that contains the most removed points (clear example for the figure)
edges_x = np.arange(ax_.min(), ax_.max() - 100, 25)
edges_y = np.arange(ay_.min(), ay_.max() - 100, 25)
best = (0, None)
for ex in edges_x:
    for ey in edges_y:
        inside = removed & (ax_ >= ex) & (ax_ < ex + 100) & (ay_ >= ey) & (ay_ < ey + 100)
        if inside.sum() > best[0]:
            best = (int(inside.sum()), (ex, ey))
wx, wy = best[1]
window = (ax_ >= wx) & (ax_ < wx + 100) & (ay_ >= wy) & (ay_ < wy + 100)
strip_y = wy + 50
strip = window & (np.abs(ay_ - strip_y) < 3.0)

fig, axes = plt.subplots(2, 2, figsize=(10, 9))
for ax, show_removed, title in ((axes[0, 0], False, "Top view, Pipeline A (all points)"),
                                (axes[0, 1], True, "Top view, points removed by noise filter in red")):
    ax.scatter(ax_[window], ay_[window], c=az_[window], s=0.15, cmap="gray_r", rasterized=True)
    if show_removed:
        sel = window & removed
        ax.scatter(ax_[sel], ay_[sel], c="red", s=0.6, rasterized=True)
    ax.set_title(title, fontsize=9)
    ax.set_aspect("equal")
    ax.set_xlabel("X (m, EPSG:2056)")
    ax.set_ylabel("Y (m)")
for ax, show_removed, title in ((axes[1, 0], False, "Side view (6 m strip), all points"),
                                (axes[1, 1], True, "Side view, removed points in red")):
    ax.scatter(ax_[strip], az_[strip], c="0.55", s=0.3, rasterized=True)
    if show_removed:
        sel = strip & removed
        ax.scatter(ax_[sel], az_[sel], c="red", s=1.0, rasterized=True)
    ax.set_title(title, fontsize=9)
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Elevation (m)")
fig.suptitle("Effect of the statistical outlier filter (mean_k = 12, multiplier = 3.0): %d points removed in the whole crop"
             % int(removed.sum()), fontsize=10)
fig.tight_layout()
fig.savefig("06_figures/fig5_noise_before_after.png", dpi=170)
plt.close(fig)

# SMRF classes of Pipeline A, whole crop (every 2nd point to keep the file light)
step = np.arange(len(ax_)) % 2 == 0
fig, ax = plt.subplots(figsize=(8, 7.5))
for cls, color, label in ((0, "#c8c8c8", "0 never classified (not last return)"),
                          (1, "#3b6fb6", "1 non-ground (SMRF)"),
                          (2, "#c4782a", "2 ground (SMRF)")):
    sel = step & (ac_ == cls)
    ax.scatter(ax_[sel], ay_[sel], c=color, s=0.1, rasterized=True, label=label)
ax.set_aspect("equal")
ax.set_xlabel("X (m, EPSG:2056)")
ax.set_ylabel("Y (m)")
ax.set_title("Ground classification of Pipeline A (filters.smrf)", fontsize=10)
leg = ax.legend(markerscale=40, fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig("06_figures/fig5_ground_classification.png", dpi=170)
plt.close(fig)

# ground-only cloud of Pipeline A
gx, gy, gz, gc = read_points("03_processed/pipeline_A_ground.laz")
fig, ax = plt.subplots(figsize=(8, 7.5))
sc = ax.scatter(gx[::2], gy[::2], c=gz[::2], s=0.1, cmap="terrain", rasterized=True)
ax.set_aspect("equal")
ax.set_xlabel("X (m, EPSG:2056)")
ax.set_ylabel("Y (m)")
ax.set_title("Ground-only point cloud, Pipeline A (%d points)" % len(gx), fontsize=10)
fig.colorbar(sc, ax=ax, shrink=0.8, label="Elevation (m)")
fig.tight_layout()
fig.savefig("06_figures/fig5_ground_only.png", dpi=170)
plt.close(fig)


# ------------------------------------------------------------------------------------------------
# DTMs
# ------------------------------------------------------------------------------------------------
def load_dtm(path):
    dataset = gdal.Open(path)
    values = dataset.GetRasterBand(1).ReadAsArray().astype("float64")
    geo = dataset.GetGeoTransform()
    values[values == NODATA] = np.nan
    return values, geo


dtm = {}
for pipeline in ("A", "B"):
    for res in ("1m", "50cm"):
        dtm[(pipeline, res)] = load_dtm(f"04_dtm/pipeline_{pipeline}_dtm_{res}.tif")

fig, axes = plt.subplots(1, 2, figsize=(11, 5))
vmin = np.nanmin([np.nanmin(dtm[("A", "1m")][0]), np.nanmin(dtm[("B", "1m")][0])])
vmax = np.nanmax([np.nanmax(dtm[("A", "1m")][0]), np.nanmax(dtm[("B", "1m")][0])])
for ax, pipeline in zip(axes, ("A", "B")):
    values, geo = dtm[(pipeline, "1m")]
    extent = [geo[0], geo[0] + geo[1] * values.shape[1], geo[3] + geo[5] * values.shape[0], geo[3]]
    image = ax.imshow(values, extent=extent, cmap="terrain", vmin=vmin, vmax=vmax)
    ax.set_title(f"DTM Pipeline {pipeline}, 1 m (NoData = white)", fontsize=9)
    ax.set_xlabel("X (m, EPSG:2056)")
    ax.set_ylabel("Y (m)")
fig.colorbar(image, ax=axes, shrink=0.8, label="Elevation (m)")
fig.savefig("06_figures/fig5_dtm_A_B_1m.png", dpi=170, bbox_inches="tight")
plt.close(fig)


def hillshade(values, resolution, azimuth=315.0, altitude=45.0):
    """Hillshade from an elevation array (NaN = NoData); explicit formula, no GDAL needed."""
    filled = np.where(np.isnan(values), np.nanmean(values), values)
    dz_dy, dz_dx = np.gradient(filled, resolution)
    slope = np.arctan(np.hypot(dz_dx, dz_dy))
    aspect = np.arctan2(dz_dy, -dz_dx)
    az = np.radians(360.0 - azimuth + 90.0)
    alt = np.radians(altitude)
    shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    shade[np.isnan(values)] = np.nan
    return shade


# 60 m x 60 m window around the largest cluster of removed points, same ground area at both resolutions
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
for ax, res, resolution in zip(axes, ("1m", "50cm"), (1.0, 0.5)):
    values, geo = dtm[("A", res)]
    col0 = int((wx + 20 - geo[0]) / geo[1])
    row0 = int((geo[3] - (wy + 80)) / abs(geo[5]))
    size = int(60 / resolution)
    sub = values[row0:row0 + size, col0:col0 + size]
    shade = hillshade(values, resolution)[row0:row0 + size, col0:col0 + size]
    ax.imshow(shade, cmap="gray", vmin=0, vmax=1)
    ax.set_title(f"DTM A hillshade, {resolution:g} m cells ({size} x {size} cells shown)", fontsize=9)
    ax.set_xticks([])
    ax.set_yticks([])
fig.suptitle("Same 60 m x 60 m area at two resolutions (NoData = black)", fontsize=10)
fig.tight_layout()
fig.savefig("06_figures/fig5_resolution_comparison.png", dpi=170)
plt.close(fig)

# surface metrics: slope, roughness (z minus mean of the 8 neighbours), share of valid cells touching NoData
rows = []
for (pipeline, res), (values, geo) in sorted(dtm.items()):
    resolution = geo[1]
    valid = ~np.isnan(values)
    filled = np.where(valid, values, 0.0)
    gy_, gx_ = np.gradient(np.where(valid, values, np.nan), resolution)
    slope_deg = np.degrees(np.arctan(np.hypot(gx_, gy_)))
    slope_deg = slope_deg[np.isfinite(slope_deg)]

    neighbour_sum = np.zeros_like(values)
    neighbour_count = np.zeros_like(values)
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            shifted_values = np.roll(np.roll(filled, dr, axis=0), dc, axis=1)
            shifted_valid = np.roll(np.roll(valid, dr, axis=0), dc, axis=1)
            neighbour_sum += shifted_values * shifted_valid
            neighbour_count += shifted_valid
    inner = np.zeros_like(valid)
    inner[1:-1, 1:-1] = True
    all_eight = valid & (neighbour_count == 8) & inner
    roughness = values[all_eight] - neighbour_sum[all_eight] / 8.0

    touches_nodata = valid & (neighbour_count < 8) & inner
    rows.append({
        "pipeline": pipeline,
        "resolution_m": resolution,
        "valid_cells": int(valid.sum()),
        "nodata_pct": round(100.0 * (~valid).mean(), 2),
        "mean_slope_deg": round(float(slope_deg.mean()), 2),
        "p90_slope_deg": round(float(np.percentile(slope_deg, 90)), 2),
        "roughness_rms_m": round(float(np.sqrt((roughness ** 2).mean())), 4),
        "valid_cells_touching_nodata_pct": round(100.0 * touches_nodata.sum() / valid.sum(), 2),
    })
with open("05_logs/dtm_surface_metrics.csv", "w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
for row in rows:
    print(row)
print("window used for zoom figures: x", wx, "y", wy)
