#!/usr/bin/env python3
"""
collect_results.py  (Member 5)

Builds the A/B comparison table required by the project brief from the real output
files and run logs. It needs only what is in the `lidar` environment:
the `pdal` command line, GDAL's Python bindings (osgeo) and numpy.

Run from the project root:
    python 07_scripts/collect_results.py

Inputs (all produced by Members 3 and 4):
    03_processed/pipeline_{A,B}_classified.laz   all points after Crop (+ outlier removal in B), SMRF classes
    03_processed/pipeline_{A,B}_ground.laz       ground points only
    04_dtm/pipeline_{A,B}_dtm_{1m,50cm}.tif      DTM rasters
    05_logs/run_{A,B}_NN.json                    run logs written by run_pipeline.py

Outputs:
    05_logs/results_comparison.csv      one row per pipeline (counts, sizes, DTM numbers)
    05_logs/runtime_by_machine.csv      mean runtime per pipeline, grouped by machine/OS
    05_logs/diff_stats_recomputed.json  difference raster statistics (B - A)
"""
import csv
import glob
import json
import os
import statistics
import subprocess
import shutil
import sys
from pathlib import Path

import numpy as np
from osgeo import gdal

gdal.UseExceptions()

PIPELINES = ["A", "B"]
RESOLUTIONS = ["1m", "50cm"]
NODATA = -9999.0

# Number of points after the Crop stage. Both pipelines start from the same cropped points.
# It is read from pipeline A's classified file, because A removes no points (no noise removal).


def count_points(laz_path):
    """Return the number of points of a LAS/LAZ file using `pdal info --summary`."""
    result = subprocess.run([(shutil.which("pdal") or str(Path(sys.prefix) / "Library" / "bin" / "pdal.exe")), "info", "--summary", laz_path],
                            capture_output=True, text=True, check=True)
    info = json.loads(result.stdout)
    return int(info["summary"]["num_points"])


def read_raster(path):
    """Return (array as float64, geotransform) of band 1."""
    dataset = gdal.Open(path)
    band = dataset.GetRasterBand(1)
    values = band.ReadAsArray().astype("float64")
    return values, dataset.GetGeoTransform()


def dtm_numbers(path):
    """NoData percentage and min/mean/max of valid cells of one DTM."""
    values, _ = read_raster(path)
    valid = values != NODATA
    return {
        "cells": int(values.size),
        "nodata_pct": round(100.0 * float((~valid).sum()) / values.size, 3),
        "z_min": round(float(values[valid].min()), 2),
        "z_mean": round(float(values[valid].mean()), 2),
        "z_max": round(float(values[valid].max()), 2),
        "size_bytes": os.path.getsize(path),
    }


def difference_stats(resolution):
    """Statistics of DTM_B - DTM_A on cells that are valid in both DTMs."""
    a, geo_a = read_raster(f"04_dtm/pipeline_A_dtm_{resolution}.tif")
    b, geo_b = read_raster(f"04_dtm/pipeline_B_dtm_{resolution}.tif")
    if geo_a != geo_b or a.shape != b.shape:
        raise RuntimeError("A and B DTMs are not on the same grid; a cell-by-cell difference is not valid.")

    valid_a = a != NODATA
    valid_b = b != NODATA
    valid_both = valid_a & valid_b
    difference = (b - a)[valid_both]

    # position of the extreme cells (cell centres)
    diff_grid = np.where(valid_both, b - a, np.nan)
    stats = {
        "grid": f"{a.shape[1]} x {a.shape[0]}",
        "pixel_size_m": geo_a[1],
        "cells_total": int(a.size),
        "valid_in_both": int(valid_both.sum()),
        "valid_only_in_A": int((valid_a & ~valid_b).sum()),
        "valid_only_in_B": int((~valid_a & valid_b).sum()),
        "mean": float(difference.mean()),
        "std": float(difference.std()),
        "min": float(difference.min()),
        "max": float(difference.max()),
        "rmse": float(np.sqrt((difference ** 2).mean())),
        "mean_abs": float(np.abs(difference).mean()),
        "cells_exactly_equal": int((difference == 0).sum()),
        "cells_abs_gt_0_1": int((np.abs(difference) > 0.1).sum()),
        "cells_abs_gt_0_5": int((np.abs(difference) > 0.5).sum()),
    }
    for name, index in (("min", np.nanargmin(diff_grid)), ("max", np.nanargmax(diff_grid))):
        row, col = np.unravel_index(index, diff_grid.shape)
        x = geo_a[0] + (col + 0.5) * geo_a[1]
        y = geo_a[3] + (row + 0.5) * geo_a[5]
        stats[f"{name}_location_xy"] = [round(x, 2), round(y, 2)]
    return stats


def runtimes_by_machine():
    """
    Group the run logs of run_pipeline.py by machine (the 'os' text stored in each log)
    and report the mean runtime of stage 1 (Crop ... SMRF ... ground LAZ) and of each DTM step.
    """
    groups = {}
    for log_path in sorted(glob.glob("05_logs/**/run_?_??.json", recursive=True)):
        log = json.load(open(log_path, encoding="utf-8"))
        pipeline_letter = os.path.basename(log_path).split("_")[1]
        machine = log["os"]
        for run in log["runs"]:
            step = os.path.basename(run["pipeline"])[:-5]       # e.g. pipeline_A, pipeline_A_dtm_1m
            key = (machine, pipeline_letter, step)
            groups.setdefault(key, []).append(run["runtime_s"])
    rows = []
    for (machine, letter, step), times in sorted(groups.items()):
        rows.append({
            "machine": machine,
            "pipeline": letter,
            "step": step,
            "n_runs": len(times),
            "mean_s": round(statistics.mean(times), 3),
            "min_s": round(min(times), 3),
            "max_s": round(max(times), 3),
            "runs_s": "/".join(f"{t:.2f}" for t in times),
        })
    return rows


def main():
    # ---- point counts ------------------------------------------------------------
    classified = {p: count_points(f"03_processed/pipeline_{p}_classified.laz") for p in PIPELINES}
    ground = {p: count_points(f"03_processed/pipeline_{p}_ground.laz") for p in PIPELINES}
    initial_after_crop = classified["A"]          # A removes nothing, so this equals the Crop output
    raw_tile_points = 21041805                    # from 01_info/info_summary.json (Member 2)

    rows = []
    for p in PIPELINES:
        row = {
            "pipeline": p,
            "noise_removal": "no" if p == "A" else "yes",
            "raw_tile_points": raw_tile_points,
            "initial_points_after_crop": initial_after_crop,
            "points_after_noise_removal": classified[p],
            "reduction_noise_removal_pct": round(100.0 * (initial_after_crop - classified[p]) / initial_after_crop, 3),
            "final_points_ground_only": ground[p],
            "reduction_final_pct": round(100.0 * (initial_after_crop - ground[p]) / initial_after_crop, 3),
            "classified_laz_bytes": os.path.getsize(f"03_processed/pipeline_{p}_classified.laz"),
            "ground_laz_bytes": os.path.getsize(f"03_processed/pipeline_{p}_ground.laz"),
        }
        for res in RESOLUTIONS:
            numbers = dtm_numbers(f"04_dtm/pipeline_{p}_dtm_{res}.tif")
            row[f"dtm_{res}_cells"] = numbers["cells"]
            row[f"dtm_{res}_nodata_pct"] = numbers["nodata_pct"]
            row[f"dtm_{res}_z_min_mean_max"] = f'{numbers["z_min"]}/{numbers["z_mean"]}/{numbers["z_max"]}'
            row[f"dtm_{res}_bytes"] = numbers["size_bytes"]
        rows.append(row)

    with open("05_logs/results_comparison.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # ---- runtimes ----------------------------------------------------------------
    runtime_rows = runtimes_by_machine()
    if runtime_rows:
        with open("05_logs/runtime_by_machine.csv", "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(runtime_rows[0].keys()))
            writer.writeheader()
            writer.writerows(runtime_rows)

    # ---- difference rasters ------------------------------------------------------
    diff = {res: difference_stats(res) for res in RESOLUTIONS}
    with open("05_logs/diff_stats_recomputed.json", "w", encoding="utf-8") as handle:
        json.dump(diff, handle, indent=2)

    # ---- print summary -----------------------------------------------------------
    for row in rows:
        print(json.dumps(row, indent=1))
    print()
    for row in runtime_rows:
        print(row["machine"][:40], row["pipeline"], row["step"], "n=%d mean=%.2f s" % (row["n_runs"], row["mean_s"]))
    print()
    print(json.dumps(diff, indent=1))


if __name__ == "__main__":
    main()
