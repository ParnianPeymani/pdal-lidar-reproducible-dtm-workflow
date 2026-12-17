#!/usr/bin/env python3
"""
idw_sweep.py  (Member 5)

Evidence for the writers.gdal (interpolation) parameters that the brief asks us to justify.
It builds the DTM of Pipeline A's ground points with several IDW radius / window_size values
at both resolutions and records the percentage of NoData cells. Nothing in 04_dtm/ is changed:
temporary rasters go to 05_logs/idw_sweep_tmp/.

Run from the project root:   python 07_scripts/idw_sweep.py
Output:                       05_logs/param_tests/idw_nodata_sweep.csv
"""
import csv
import json
import os
import subprocess
import shutil
import sys
from pathlib import Path

from osgeo import gdal

gdal.UseExceptions()

GROUND_LAZ = "03_processed/pipeline_A_ground.laz"
TMP_DIR = "05_logs/idw_sweep_tmp"
OUT_CSV = "05_logs/param_tests/idw_nodata_sweep.csv"
NODATA = -9999.0

RESOLUTIONS_M = [1.0, 0.5]
RADII_M = [0.5, 1.0, 1.5, 2.0, 3.0]
WINDOW_SIZES_CELLS = [0, 3, 6]      # 0 = no hole filling; the fill reach is window_size * resolution

os.makedirs(TMP_DIR, exist_ok=True)
os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)

rows = []
for resolution in RESOLUTIONS_M:
    for radius in RADII_M:
        for window in WINDOW_SIZES_CELLS:
            tif_path = os.path.join(TMP_DIR, "tmp.tif")
            pipeline = {"pipeline": [
                {"type": "readers.las", "filename": GROUND_LAZ},
                {"type": "writers.gdal", "filename": tif_path, "resolution": resolution,
                 "output_type": "idw", "radius": radius, "window_size": window,
                 "data_type": "float32", "nodata": NODATA},
            ]}
            json_path = os.path.join(TMP_DIR, "tmp.json")
            with open(json_path, "w") as handle:
                json.dump(pipeline, handle)
            result = subprocess.run([(shutil.which("pdal") or str(Path(sys.prefix) / "Library" / "bin" / "pdal.exe")), "pipeline", json_path], capture_output=True, text=True)
            if result.returncode != 0:
                rows.append([resolution, radius, window, "error"])
                continue
            dataset = gdal.Open(tif_path)          # keep a reference: the band is invalid if the dataset is freed
            values = dataset.GetRasterBand(1).ReadAsArray()
            dataset = None
            nodata_pct = 100.0 * float((values == NODATA).sum()) / values.size
            rows.append([resolution, radius, window, round(nodata_pct, 2)])
            print(resolution, radius, window, round(nodata_pct, 2))

with open(OUT_CSV, "w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["resolution_m", "idw_radius_m", "window_size_cells", "nodata_pct"])
    writer.writerows(rows)

shutil.rmtree(TMP_DIR, ignore_errors=True)      # remove the temporary rasters
