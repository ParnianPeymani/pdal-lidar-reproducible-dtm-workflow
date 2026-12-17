#!/usr/bin/env python3
"""
smrf_sweep_check.py  (Member 5)

Checks the SMRF parameters of Pipeline A against the provider ground class. Pipeline A keeps every point and
its order, so the SMRF result can be compared with the provider class point by point.
For each parameter set it writes a classified LAZ with PDAL, then prints precision, recall, F1 and the roof
leakage (share of predicted ground points that the provider class calls building, class 6).

Run from the project root (needs pdal in PATH, laspy and numpy):
    python 07_scripts/smrf_sweep_check.py
Input : 00_raw/input_cropped_by_member2.laz (has the provider classes)
Output: 05_logs/param_tests/smrf_sweep_m5.csv
"""
import csv
import json
import os
import subprocess
import time

import laspy
import numpy as np

INPUT = "00_raw/input_cropped_by_member2.laz"
BOUNDS = "([2533250,2533550],[1152400,1152700])"
TMP = "05_logs/smrf_tmp"
OUT = "05_logs/param_tests/smrf_sweep_m5.csv"
os.makedirs(TMP, exist_ok=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)

provider = laspy.read(INPUT)
provider_class = np.asarray(provider.classification)
provider_ground = provider_class == 2
provider_building = provider_class == 6
n_provider_ground = int(provider_ground.sum())

BASE = dict(cell=1.0, slope=0.1, window=30.0, threshold=0.3, scalar=1.25)   # values used in the project
runs = []
for slope in [0.05, 0.1, 0.15, 0.2, 0.3]:
    runs.append(dict(BASE, slope=slope))
for threshold in [0.2, 0.5]:
    runs.append(dict(BASE, threshold=threshold))
runs.append(dict(BASE, scalar=2.0))
for window in [18.0, 60.0]:
    runs.append(dict(BASE, window=window))
for cell in [0.5, 2.0]:
    runs.append(dict(BASE, cell=cell))

rows = []
for p in runs:
    out_laz = os.path.join(TMP, "tmp_classified.laz")
    pipeline = {"pipeline": [
        {"type": "readers.las", "filename": INPUT},
        {"type": "filters.crop", "bounds": BOUNDS},
        {"type": "filters.assign", "assignment": "Classification[:]=0"},
        {"type": "filters.smrf", "cell": p["cell"], "slope": p["slope"], "window": p["window"],
         "threshold": p["threshold"], "scalar": p["scalar"]},
        {"type": "writers.las", "filename": out_laz, "compression": "laszip"},
    ]}
    json_path = os.path.join(TMP, "tmp.json")
    json.dump(pipeline, open(json_path, "w"))
    start = time.perf_counter()
    subprocess.run(["pdal", "pipeline", json_path], check=True, capture_output=True)
    seconds = time.perf_counter() - start

    result = laspy.read(out_laz)
    assert len(result.x) == len(provider_class), "point count changed"
    predicted_ground = np.asarray(result.classification) == 2
    tp = int((predicted_ground & provider_ground).sum())
    fp = int((predicted_ground & ~provider_ground).sum())
    precision = tp / (tp + fp)
    recall = tp / n_provider_ground
    f1 = 2 * precision * recall / (precision + recall)
    leak = 100.0 * int((predicted_ground & provider_building).sum()) / int(predicted_ground.sum())
    row = dict(p, ground_points=int(predicted_ground.sum()), precision=round(precision, 4),
               recall=round(recall, 4), f1=round(f1, 4), roof_leak_pct=round(leak, 3), runtime_s=round(seconds, 2))
    rows.append(row)
    print(row)

with open(OUT, "w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
