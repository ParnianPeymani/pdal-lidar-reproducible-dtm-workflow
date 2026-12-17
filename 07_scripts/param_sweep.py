#!/usr/bin/env python3
"""Parameter sweep for filters.outlier and filters.smrf (Member 3).

Usage (project root, env `lidar`; needs python-pdal + numpy):
    python 07_scripts/param_sweep.py <input.laz> "([xmin,xmax],[ymin,ymax])" [--smrf-only-subset]

Outputs  05_logs/param_tests/outlier_sweep.csv  and  smrf_sweep.csv
SMRF is compared with the provider's ground class (2) as a REFERENCE (not absolute truth):
precision, recall, F1, Cohen's kappa, plus building_leak_pct = share of SMRF-ground points
that the provider labelled as building (class 6) -> detects roofs classified as ground.
The noise-removed cloud is computed once and reused for every SMRF run.
"""
import sys, csv, time, os, json
import numpy as np, pdal

src, bounds = sys.argv[1], sys.argv[2]
os.makedirs("05_logs/param_tests", exist_ok=True)

def run(stages, arrays=None):
    p = pdal.Pipeline(json.dumps({"pipeline": stages}), arrays=arrays) if arrays else pdal.Pipeline(json.dumps({"pipeline": stages}))
    t = time.perf_counter(); p.execute()
    return p.arrays[0], time.perf_counter() - t

base = [{"type": "readers.las", "filename": src},
        {"type": "filters.crop", "bounds": bounds},
        {"type": "filters.ferry", "dimensions": "Classification => ProviderClass"},
        {"type": "filters.assign", "assignment": "Classification[:]=0"}]

def metrics(a):
    g = a["Classification"] == 2
    r = dict(points=len(a), ground=int(g.sum()), ground_pct=round(100*float(g.mean()), 2))
    ref = a["ProviderClass"] == 2
    tp = int((g & ref).sum()); fp = int((g & ~ref).sum()); fn = int((~g & ref).sum()); tn = int((~g & ~ref).sum())
    N = tp+fp+fn+tn
    pr = tp/(tp+fp) if tp+fp else 0; rc = tp/(tp+fn) if tp+fn else 0
    po = (tp+tn)/N; pe = ((tp+fp)*(tp+fn)+(fn+tn)*(fp+tn))/N**2
    r.update(precision=round(pr, 4), recall=round(rc, 4), f1=round(2*pr*rc/(pr+rc), 4) if pr+rc else 0,
             kappa=round((po-pe)/(1-pe), 4) if pe < 1 else 0,
             building_leak_pct=round(100*float(((a["ProviderClass"] == 6) & g).sum())/max(int(g.sum()), 1), 2))
    return r

# ---- outlier sweep
rows = []
for k in (8, 12, 20):
    for m in (1.5, 2.2, 3.0):
        a, dt = run(base + [{"type": "filters.outlier", "method": "statistical", "mean_k": k, "multiplier": m, "class": 7}])
        n7 = int((a["Classification"] == 7).sum())
        rows.append(dict(mean_k=k, multiplier=m, points=len(a), noise=n7,
                         noise_pct=round(100*n7/len(a), 4), runtime_s=round(dt, 3)))
        print("outlier", rows[-1], flush=True)
with open("05_logs/param_tests/outlier_sweep.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)

# ---- smrf sweep. Reference cloud = Pipeline B logic (noise removed once), plus A-style (no removal)
clean, _ = run(base + [{"type": "filters.outlier", "method": "statistical", "mean_k": 12, "multiplier": 2.2},
                       {"type": "filters.expression", "expression": "Classification != 7"}])
clean = clean.copy(); clean["Classification"] = 0
rows = []
for slope in (0.15, 0.2, 0.3):
    for window in (18, 30, 60, 120):
        for thr in (0.2, 0.3, 0.5):
            a, dt = run([{"type": "filters.smrf", "cell": 1.0, "slope": slope, "window": window,
                          "threshold": thr, "scalar": 1.25}], arrays=[clean])
            r = dict(slope=slope, window=window, threshold=thr, scalar=1.25, runtime_s=round(dt, 3)); r.update(metrics(a))
            rows.append(r); print("smrf", r, flush=True)
with open("05_logs/param_tests/smrf_sweep.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
print("done")
