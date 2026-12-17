#!/usr/bin/env python3
"""
idw_radius_ties.py  (Member 5)

Shows why DTMs built from two files that hold the same points (for example the cropped file of Member 2 and the raw tile)
differ slightly: points exactly on the IDW radius are included or not depending on floating-point rounding.
For several radii it builds the DTM of both ground files and counts the cells whose value differs.

Run from the project root (pdal in PATH, gdal and numpy in the lidar environment):
    python 07_scripts/idw_radius_ties.py <ground_laz_1> <ground_laz_2>
Example (ground file made from the cropped file, ground file made from the raw tile):
    python 07_scripts/idw_radius_ties.py ground_from_cropped.laz ground_from_raw.laz
Output: 05_logs/param_tests/idw_radius_ties_m5.csv
"""
import csv
import json
import os
import sys

import numpy as np
import subprocess
from osgeo import gdal

gdal.UseExceptions()
if len(sys.argv) != 3:
    sys.exit(__doc__)
FILE_1, FILE_2 = sys.argv[1], sys.argv[2]
TMP = "05_logs/idw_ties_tmp"
OUT = "05_logs/param_tests/idw_radius_ties_m5.csv"
os.makedirs(TMP, exist_ok=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
NODATA = -9999.0

RESOLUTIONS = [1.0, 0.5]
RADII = [0.5, 0.75, 1.0, 1.005, 1.25, 1.5, 1.505, 2.0, 2.005, 3.0]


def build_dtm(laz, resolution, radius, tif):
    pipeline = {"pipeline": [
        {"type": "readers.las", "filename": laz},
        {"type": "writers.gdal", "filename": tif, "resolution": resolution, "output_type": "idw",
         "radius": radius, "window_size": 3, "data_type": "float32", "nodata": NODATA}]}
    json_path = os.path.join(TMP, "tmp.json")
    json.dump(pipeline, open(json_path, "w"))
    subprocess.run(["pdal", "pipeline", json_path], check=True, capture_output=True)
    dataset = gdal.Open(tif)
    values = dataset.GetRasterBand(1).ReadAsArray().astype("float64")
    geo = dataset.GetGeoTransform()
    dataset = None
    return values, geo


rows = []
for resolution in RESOLUTIONS:
    for radius in RADII:
        a, geo_a = build_dtm(FILE_1, resolution, radius, os.path.join(TMP, "a.tif"))
        b, geo_b = build_dtm(FILE_2, resolution, radius, os.path.join(TMP, "b.tif"))
        both = (a != NODATA) & (b != NODATA)
        differing = np.abs(a - b)[both] > 1e-6
        row = {
            "resolution_m": resolution, "idw_radius_m": radius, "same_grid": geo_a == geo_b,
            "radius_is_multiple_of_1cm": abs(radius * 100 - round(radius * 100)) < 1e-9,
            "cells_compared": int(both.sum()), "cells_differing": int(differing.sum()),
            "max_abs_difference_m": float(np.abs(a - b)[both].max()) if both.any() else 0.0,
        }
        rows.append(row)
        print(row, flush=True)
with open(OUT, "w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
