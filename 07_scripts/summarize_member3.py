#!/usr/bin/env python3
"""Collect counts, runtimes, validation vs provider class 2 and DTM stats for runs A/B (Member 3).
Run from project root after run_pipeline.py: python 07_scripts/summarize_member3.py"""
import json, glob, os, hashlib, csv, statistics
import numpy as np, pdal
from osgeo import gdal
gdal.UseExceptions()
INIT = None
def arr(f):
    p = pdal.Pipeline(json.dumps({"pipeline": [f]})); p.execute(); return p.arrays[0]
raw = "00_raw/input_cropped_by_member2.laz"
ref = arr(raw)
INIT = len(ref)
rows = []
import sys
IDS = sys.argv[1:] or ["A", "B"]
for P in IDS:
    logs = sorted(glob.glob(f"05_logs/run_{P}_0?.json"))
    t_main = [r["runs"][0]["runtime_s"] for r in map(lambda l: json.load(open(l)), logs)]
    cls = arr(f"03_processed/pipeline_{P}_classified.laz"); gr = arr(f"03_processed/pipeline_{P}_ground.laz")
    # validation vs provider class 2: match by XYZ key on full classified output
    key = lambda a: np.rec.fromarrays([np.round(a["X"], 3), np.round(a["Y"], 3), np.round(a["Z"], 3)])
    rk = {tuple(k): c for k, c in zip(zip(*[np.round(ref[d], 3) for d in "XYZ"]), ref["Classification"])}
    prov = np.array([rk.get(k, 0) for k in zip(*[np.round(cls[d], 3) for d in "XYZ"])])
    g = cls["Classification"] == 2; r_ = prov == 2
    tp = (g & r_).sum(); fp = (g & ~r_).sum()
    # recall against ALL provider ground points of the raw crop (removed points count as missed)
    rec = tp / (ref["Classification"] == 2).sum(); pr = tp / g.sum()
    row = dict(pipeline=P, noise_removal="no" if P == "A" else "yes", initial_points=INIT, final_points=len(cls),
               reduction_pct=round(100 * (INIT - len(cls)) / INIT, 3), ground_points=len(gr),
               ground_pct_of_final=round(100 * len(gr) / len(cls), 2),
               precision_vs_provider=round(float(pr), 4), recall_vs_provider=round(float(rec), 4),
               f1_vs_provider=round(float(2 * pr * rec / (pr + rec)), 4),
               building_leak_pct=round(100 * float(((prov == 6) & g).sum() / g.sum()), 3),
               runtime_stage1_mean_s=round(statistics.mean(t_main), 2),
               runtime_stage1_runs_s="/".join(f"{t:.2f}" for t in t_main),
               classified_laz_MB=round(os.path.getsize(f"03_processed/pipeline_{P}_classified.laz") / 1e6, 2),
               ground_laz_MB=round(os.path.getsize(f"03_processed/pipeline_{P}_ground.laz") / 1e6, 2))
    for res in ("50cm", "1m"):
        tif = f"04_dtm/pipeline_{P}_dtm_{res}.tif"; ds = gdal.Open(tif); b = ds.GetRasterBand(1)
        a = b.ReadAsArray(); nd = b.GetNoDataValue(); m = a != nd
        row[f"dtm_{res}_size"] = f"{ds.RasterXSize}x{ds.RasterYSize}"; row[f"dtm_{res}_nodata_pct"] = round(100 * float((~m).mean()), 3)
        row[f"dtm_{res}_min_mean_max"] = f"{a[m].min():.2f}/{a[m].mean():.2f}/{a[m].max():.2f}"
        row[f"dtm_{res}_MB"] = round(os.path.getsize(tif) / 1e6, 3)
        t = [json.load(open(l))["runs"][1 + (0 if res == "1m" else 1)]["runtime_s"] for l in logs]
        row[f"dtm_{res}_runtime_mean_s"] = round(statistics.mean(t), 2)
    rows.append(row)
with open("05_logs/results_member3.csv" if IDS == ["A", "B"] else "05_logs/results_" + "_".join(IDS) + ".csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
for r in rows: print(json.dumps(r, indent=1))
# A-B difference on common ground (DTM)
for res in ("50cm", "1m") if IDS == ["A", "B"] else ():
    A = gdal.Open(f"04_dtm/pipeline_A_dtm_{res}.tif").ReadAsArray().astype(float)
    B = gdal.Open(f"04_dtm/pipeline_B_dtm_{res}.tif").ReadAsArray().astype(float)
    m = (A != -9999) & (B != -9999); d = (B - A)[m]
    print(res, "diff B-A: n", int(m.sum()), "mean %.4f rmse %.4f max|d| %.3f p99|d| %.3f" % (d.mean(), np.sqrt((d**2).mean()), np.abs(d).max(), np.percentile(np.abs(d), 99)),
          "nodata A/B px", int((A == -9999).sum()), int((B == -9999).sum()))
# reproducibility: determinism across runs is checked by hashing outputs (rerun stage 1 twice)
