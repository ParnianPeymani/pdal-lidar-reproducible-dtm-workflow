#!/usr/bin/env python3
"""
compare_to_reference.py  (Member 5)

Measures how far each DTM of the project (Pipelines A and B, 1 m and 0.5 m) is from an independent reference terrain model,
for example swisstopo swissALTI3D (https://www.swisstopo.admin.ch/en/height-model-swissalti3d, 0.5 m or 2 m GeoTIFF, LV95 / LN02;
the same tile 2533-1152 as the point cloud). Without such a reference nobody can say whether noise removal improved the DTM.

Important: swissALTI3D is itself derived from airborne laser data, so it tests agreement with swisstopo's own ground surface,
not with the true ground. Say so in the report.

Run from the project root inside the lidar environment:
    python 07_scripts/compare_to_reference.py path/to/swissalti3d_tile.tif
Output: 05_logs/reference_comparison.csv  (one row per DTM)  and a printed summary.

How it works, step by step
 1. The reference is resampled (bilinear) onto the grid of each DTM, so cells line up exactly.
 2. Only cells that have a value in the reference and in the DTM are used.
 3. d = DTM - reference. We report mean, RMSE, mean absolute error, 95th percentile of |d| and NMAD (1.4826 * median(|d - median(d)|), robust to outliers).
 4. For every resolution we also report on the cells valid in BOTH A and B: RMSE of A, RMSE of B, and the share of cells where B is closer to the reference than A.
"""
import csv
import os
import sys

import numpy as np
from osgeo import gdal

gdal.UseExceptions()
NODATA = -9999.0
if len(sys.argv) != 2:
    sys.exit(__doc__)
REFERENCE = sys.argv[1]
PAIRS = [("A", "1m"), ("B", "1m"), ("A", "50cm"), ("B", "50cm")]


def read_band(dataset):
    band = dataset.GetRasterBand(1)
    values = band.ReadAsArray().astype("float64")
    nodata = band.GetNoDataValue()
    if nodata is not None:
        values[values == nodata] = np.nan
    return values


def reference_on_grid_of(dtm_path):
    """Resample the reference onto the grid of one DTM (same size, same cell edges)."""
    dtm = gdal.Open(dtm_path)
    geo = dtm.GetGeoTransform()
    width, height = dtm.RasterXSize, dtm.RasterYSize
    bounds = (geo[0], geo[3] + geo[5] * height, geo[0] + geo[1] * width, geo[3])
    resampled = gdal.Warp("", REFERENCE, format="MEM", outputBounds=bounds, width=width, height=height,
                          resampleAlg="bilinear", dstNodata=-99999)
    values = resampled.GetRasterBand(1).ReadAsArray().astype("float64")
    values[values == -99999] = np.nan
    return values


def read_dtm(path):
    values = read_band(gdal.Open(path))
    values[values == NODATA] = np.nan
    return values


def statistics(d):
    return {
        "cells": int(d.size), "mean_m": float(d.mean()), "rmse_m": float(np.sqrt((d ** 2).mean())),
        "mae_m": float(np.abs(d).mean()), "p95_abs_m": float(np.percentile(np.abs(d), 95)),
        "nmad_m": float(1.4826 * np.median(np.abs(d - np.median(d)))),
    }


rows = []
dtms = {}
for letter, res in PAIRS:
    path = f"04_dtm/pipeline_{letter}_dtm_{res}.tif"
    dtm = read_dtm(path)
    ref = reference_on_grid_of(path)
    dtms[(letter, res)] = (dtm, ref)
    valid = ~np.isnan(dtm) & ~np.isnan(ref)
    row = {"dtm": os.path.basename(path), "pipeline": letter, "resolution": res}
    row.update(statistics((dtm - ref)[valid]))
    rows.append(row)

for res in ("1m", "50cm"):
    a, ref = dtms[("A", res)]
    b, _ = dtms[("B", res)]
    both = ~np.isnan(a) & ~np.isnan(b) & ~np.isnan(ref)
    da, db = np.abs(a - ref)[both], np.abs(b - ref)[both]
    differ = da != db
    print(f"[{res}] cells valid in A, B and reference: {int(both.sum())} | RMSE A {np.sqrt((da**2).mean()):.4f} m, "
          f"RMSE B {np.sqrt((db**2).mean()):.4f} m | cells where A and B differ: {int(differ.sum())}, "
          f"B closer to the reference in {100.0 * (db[differ] < da[differ]).mean() if differ.any() else 0:.1f} % of them")

os.makedirs("05_logs", exist_ok=True)
with open("05_logs/reference_comparison.csv", "w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
for r in rows:
    print(r["dtm"], {k: round(v, 4) if isinstance(v, float) else v for k, v in r.items() if k not in ("dtm", "pipeline", "resolution")})
