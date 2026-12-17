#!/usr/bin/env python3
"""
smrf_grid_sweep.py  (Member 5)

Full grid of SMRF parameters on Pipeline A (no noise removal), evaluated against the provider ground class like
smrf_sweep_check.py. Used by the parameter explorer of the geoportal.

Run from the project root (pdal in PATH, laspy and numpy installed):
    python 07_scripts/smrf_grid_sweep.py
Input : 00_raw/input_cropped_by_member2.laz
Output: 05_logs/param_tests/smrf_grid_m5.csv   (one row per parameter set, appended as it goes)
Optional: python 07_scripts/smrf_grid_sweep.py 0.05 0.1   runs only these slopes (delete the CSV first for a clean start)
"""
import csv
import itertools
import json
import os
import subprocess
import sys

import laspy
import numpy as np

INPUT = "00_raw/input_cropped_by_member2.laz"
BOUNDS = "([2533250,2533550],[1152400,1152700])"
TMP = "05_logs/smrf_grid_tmp"
OUT = "05_logs/param_tests/smrf_grid_m5.csv"
os.makedirs(TMP, exist_ok=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)

provider = laspy.read(INPUT)
provider_class = np.asarray(provider.classification)
provider_ground = provider_class == 2
provider_building = provider_class == 6
n_provider_ground = int(provider_ground.sum())

SLOPES = [float(v) for v in sys.argv[1:]] or [0.05, 0.1, 0.15, 0.2, 0.3]   # optional: run only some slopes (rows are appended)
WINDOWS = [18.0, 30.0, 60.0]
THRESHOLDS = [0.2, 0.3, 0.5]
CELL, SCALAR = 1.0, 1.25

fields = ["slope", "window", "threshold", "cell", "scalar", "ground_points", "precision", "recall", "f1", "roof_leak_pct"]
new_file = not os.path.exists(OUT) or os.path.getsize(OUT) == 0
with open(OUT, "a", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    if new_file:
        writer.writeheader()
    for slope, window, threshold in itertools.product(SLOPES, WINDOWS, THRESHOLDS):
        out_laz = os.path.join(TMP, "tmp.laz")
        pipeline = {"pipeline": [
            {"type": "readers.las", "filename": INPUT},
            {"type": "filters.crop", "bounds": BOUNDS},
            {"type": "filters.assign", "assignment": "Classification[:]=0"},
            {"type": "filters.smrf", "cell": CELL, "slope": slope, "window": window, "threshold": threshold, "scalar": SCALAR},
            {"type": "writers.las", "filename": out_laz, "compression": "laszip"},
        ]}
        json_path = os.path.join(TMP, "tmp.json")
        json.dump(pipeline, open(json_path, "w"))
        subprocess.run(["pdal", "pipeline", json_path], check=True, capture_output=True)
        predicted = np.asarray(laspy.read(out_laz).classification) == 2
        tp = int((predicted & provider_ground).sum())
        fp = int((predicted & ~provider_ground).sum())
        precision, recall = tp / (tp + fp), tp / n_provider_ground
        f1 = 2 * precision * recall / (precision + recall)
        leak = 100.0 * int((predicted & provider_building).sum()) / int(predicted.sum())
        row = dict(slope=slope, window=window, threshold=threshold, cell=CELL, scalar=SCALAR, ground_points=int(predicted.sum()),
                   precision=round(precision, 4), recall=round(recall, 4), f1=round(f1, 4), roof_leak_pct=round(leak, 3))
        writer.writerow(row)
        handle.flush()
        print(row, flush=True)
