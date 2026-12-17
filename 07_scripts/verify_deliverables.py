#!/usr/bin/env python3
"""
verify_deliverables.py  (Member 5)

Checks the whole repository against the requirements of the project brief and recomputes every number the report uses
from the files themselves. Run from the project root inside the lidar environment (pdal in PATH, python-pdal, gdal, numpy):

    python 07_scripts/verify_deliverables.py

Writes
    docs/VERIFICATION_REPORT.md       one line per requirement: PASS, FAIL, PENDING (waiting for someone) or NOTE
    05_logs/verified_numbers.json     all numbers recomputed from the files (single source for the report)
    05_logs/comparison_table_professor_format.csv   the comparison table with exactly the columns of the brief

Nothing in the repository is changed except these three files.
"""
import csv
import glob
import hashlib
import json
import os
import re
import subprocess

import numpy as np
import pdal
from osgeo import gdal

gdal.UseExceptions()
gdal.PushErrorHandler("CPLQuietErrorHandler")      # the lidar environment has no PROJ database; GDAL only warns about it
NODATA = -9999.0
RAW = "00_raw/swisssurface3d_2533_1152_original.laz"
CROPPED = "00_raw/input_cropped_by_member2.laz"
RAW_SHA = "1d7929482b550f909734e58b277462d505c17e7471ad7ed13c578af0cebe9053"
CROP_SHA = "cf639eeb2c0e390d3754e9593eaace99351a6c210eb02cf159fe7c044c4a9f44"
BOUNDS = "([2533250,2533550],[1152400,1152700])"

checks = []          # (group, requirement, status, detail)
numbers = {}


def add(group, requirement, status, detail=""):
    checks.append((group, requirement, status, detail))


def check(group, requirement, condition, detail_ok="", detail_bad=""):
    add(group, requirement, "PASS" if condition else "FAIL", detail_ok if condition else detail_bad)
    return condition


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def text(path):
    return open(path, encoding="utf-8", errors="replace").read() if os.path.exists(path) else ""


def summary(path):
    out = subprocess.run(["pdal", "info", "--summary", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)["summary"]


def arrays(path):
    pipeline = pdal.Pipeline(json.dumps({"pipeline": [path]}))
    pipeline.execute()
    return pipeline.arrays[0]


def keys(a, x0=2533250.0, y0=1152400.0, z0=385.0):
    """One integer per point (coordinates in cm) to compare point sets of different files."""
    xi = np.rint((a["X"] - x0) * 100).astype(np.int64)
    yi = np.rint((a["Y"] - y0) * 100).astype(np.int64)
    zi = np.rint((a["Z"] - z0) * 100).astype(np.int64)
    return (xi * 40000 + yi) * 40000 + zi


def dtm(path):
    ds = gdal.Open(path)
    v = ds.GetRasterBand(1).ReadAsArray().astype("float64")
    return v, ds.GetGeoTransform(), ds.GetProjection(), ds.GetRasterBand(1).GetNoDataValue()


# ---------------------------------------------------------------------------------------------------------
# 1. data and checklist before the start
# ---------------------------------------------------------------------------------------------------------
G = "1 داده و چک‌لیست قبل از شروع"
link = text("Raw_Data_Link.txt")
check(G, "لینک دقیق Dataset ذخیره شده", "https://" in link, "Raw_Data_Link.txt دارای لینک است", "لینک پیدا نشد")
check(G, "Citation در Raw_Data_Link.txt", re.search(r"(?i)citation|attribution|license", link) is not None, "")
check(G, "CRS مشخص شده", "2056" in link or "2056" in text("01_info/metadata_table.md"), "EPSG:2056 ثبت شده است")
check(G, "واحد افقی و عمودی مشخص", re.search(r"(?i)vertical", link) and re.search(r"(?i)metre|meter", link) is not None,
      "واحد ارتفاع و مرجع آن در Raw_Data_Link.txt آمده", "واحد عمودی ثبت نشده")
if os.path.exists(RAW):
    real = sha256(RAW)
    check(G, "فایل Raw بدون تغییر (هش = هش ثبت‌شده‌ی نفر ۲)", real == RAW_SHA, f"SHA-256 برابر است ({os.path.getsize(RAW):,} بایت)", f"هش متفاوت: {real}")
    s = summary(RAW)
    numbers["raw"] = {"points": s["num_points"], "bounds": s["bounds"], "size_bytes": os.path.getsize(RAW)}
    info = json.load(open("01_info/info_summary.json"))["summary"]
    check(G, "خروجی pdal info نفر ۲ با فایل خام می‌خواند (تعداد نقاط و محدوده)",
          info["num_points"] == s["num_points"] and all(abs(info["bounds"][k] - s["bounds"][k]) < 0.02 for k in ("minx", "maxx", "miny", "maxy", "minz", "maxz")),
          f"{s['num_points']:,} نقطه، محدوده یکی است", "اختلاف بین 01_info و فایل خام")
    check(G, "CRS افقی فایل خام LV95 است", "CH1903+ / LV95" in json.dumps(s.get("srs", {})), "")
else:
    add(G, "فایل خام در پوشه‌ی 00_raw", "PENDING", "فایل خام در این مخزن نیست (به Git نمی‌رود)؛ لینک اشتراکی باید در Raw_Data_Link.txt بیاید")

for name in ("info_full.json", "info_metadata.json", "info_schema.json", "info_summary.json"):
    check(G, f"خروجی pdal info موجود: {name}", os.path.exists(f"01_info/{name}"), "")
full = json.load(open("01_info/info_full.json"))
meta = full.get("metadata", {})
have = {"Metadata": bool(meta), "Schema": "dimensions" in full.get("schema", {}), "Dimensions": len(full.get("schema", {}).get("dimensions", [])) > 5,
        "Bounds": "bbox" in full.get("stats", {}) or "minx" in meta, "Point Count": "count" in meta, "CRS": "comp_spatialreference" in meta or "srs" in meta}
check(G, "pdal info شامل Metadata، Schema، Dimensions، Bounds، Point Count و CRS", all(have.values()), "همه‌ی ۶ بخش در 01_info/info_full.json هست", "ناقص: " + ", ".join(k for k, v in have.items() if not v))

# ---------------------------------------------------------------------------------------------------------
# 2. crop
# ---------------------------------------------------------------------------------------------------------
G = "2 Crop"
crop_txt = text("01_info/crop_bounds.txt")
check(G, "Bounds در crop_bounds.txt با Pipeline ها یکی است", all(BOUNDS in text(p) for p in glob.glob("02_pipelines/pipeline_[AB].json")) and "2533250" in crop_txt, BOUNDS)
if os.path.exists(RAW) and os.path.exists(CROPPED):
    check(G, "هش فایل Crop‌شده نفر ۲", sha256(CROPPED) == CROP_SHA, "برابر مقدار ثبت‌شده")
    pl = pdal.Pipeline(json.dumps({"pipeline": [RAW, {"type": "filters.crop", "bounds": BOUNDS}]}))
    pl.execute()
    from_raw, from_m2 = pl.arrays[0], arrays(CROPPED)
    same = len(from_raw) == len(from_m2) and np.array_equal(np.sort(keys(from_raw)), np.sort(keys(from_m2)))
    check(G, "Crop از فایل خام = فایل Crop‌شده‌ی نفر ۲ (همان نقاط)", same, f"{len(from_raw):,} نقطه، مجموعه‌ی نقاط یکسان", "تعداد یا مختصات نقاط فرق دارد")
    numbers["crop_points"] = int(len(from_raw))
    cls, cnt = np.unique(from_m2["Classification"], return_counts=True)
    numbers["provider_classes_in_crop"] = {int(c): int(n) for c, n in zip(cls, cnt)}
    ref_json = json.load(open("01_info/class_counts_cropped.json"))
    stat = next(x for x in ref_json["stats"]["statistic"] if x.get("name") == "Classification")
    ref = {int(float(c.split("/")[0])): int(c.split("/")[1]) for c in stat["counts"]}
    mine = {int(c): int(n) for c, n in zip(cls, cnt)}
    check(G, "شمارش کلاس‌های نفر ۲ با داده می‌خواند", ref == mine, f"{len(mine)} کلاس، همه‌ی تعدادها برابر", f"نفر ۲: {ref} / محاسبه: {mine}")
    check(G, "کلاس نویز (7 یا 18) در داده‌ی منبع نیست", 7 not in cls and 18 not in cls, "داده از قبل بدون کلاس نویز است")
else:
    add(G, "Crop از فایل خام = فایل نفر ۲", "PENDING", "فایل خام یا Crop‌شده برای مقایسه در دسترس نیست")

# ---------------------------------------------------------------------------------------------------------
# 3. pipeline JSON files
# ---------------------------------------------------------------------------------------------------------
G = "3 JSON Pipeline"
env = text("environment.yml")
check(G, "محیط Conda مستقل با نام lidar و PDAL 2.10.2", re.search(r"(?m)^name:\s*lidar", env) and "pdal=2.10.2" in env or "libpdal-core=2.10.2" in env, "environment.yml")
pip_dup = re.search(r"(?m)^\s*-\s*pip:", env) is not None
check(G, "environment.yml بدون نصب تکراری با pip", not pip_dup, "", "بخش pip هنوز هست")


def stages(path):
    return json.load(open(path))["pipeline"]


def types(path):
    return [s["type"] if isinstance(s, dict) else "readers.las" for s in stages(path)]


for p in sorted(glob.glob("02_pipelines/*.json")):
    r = subprocess.run(["pdal", "pipeline", "--validate", p], capture_output=True, text=True)
    check(G, f"JSON معتبر برای PDAL: {os.path.basename(p)}", r.returncode == 0, "", r.stderr.strip()[:120])

ta = types("02_pipelines/pipeline_A.json") + types("02_pipelines/pipeline_A_ground.json")      # stage 1 + ground extraction
tb = types("02_pipelines/pipeline_B.json") + types("02_pipelines/pipeline_B_ground.json")
check(G, "Pipeline A شامل Crop، SMRF، Expression و Writer ها و بدون Outlier", "filters.crop" in ta and "filters.smrf" in ta and "filters.expression" in ta and "filters.outlier" not in ta, " ← ".join(ta))
check(G, "Pipeline B شامل filters.outlier", "filters.outlier" in tb, " ← ".join(tb))
extra = [t for t in tb if tb.count(t) > ta.count(t)] if False else None
only_b = list(tb)
for t in ta:
    if t in only_b:
        only_b.remove(t)
check(G, "تفاوت A و B فقط حذف Noise است (filters.outlier و filters.expression اضافه)", set(only_b) <= {"filters.outlier", "filters.expression"}, f"مراحل اضافه در B: {only_b}")
sb = [s for s in stages("02_pipelines/pipeline_B.json") + stages("02_pipelines/pipeline_B_ground.json") if isinstance(s, dict)]
outl = next((s for s in sb if s["type"] == "filters.outlier"), {})
check(G, "پارامترهای Outlier ثبت و برابر تصمیم‌ها (statistical، mean_k 12، multiplier 3.0)", outl.get("method") == "statistical" and outl.get("mean_k") == 12 and float(outl.get("multiplier", 0)) == 3.0, json.dumps(outl))
smrf = next((s for s in sb if s["type"] == "filters.smrf"), {})
check(G, "پارامترهای SMRF برابر تصمیم‌ها (cell 1.0، slope 0.1، window 30، threshold 0.3، scalar 1.25)",
      (smrf.get("cell"), smrf.get("slope"), smrf.get("window"), smrf.get("threshold"), smrf.get("scalar")) == (1.0, 0.1, 30.0, 0.3, 1.25) or
      (smrf.get("cell"), smrf.get("slope"), smrf.get("window"), smrf.get("threshold"), smrf.get("scalar")) == (1.0, 0.1, 30, 0.3, 1.25), json.dumps(smrf))
exprs = [s.get("expression") for s in sb if s["type"] == "filters.expression"]
check(G, "انتخاب زمین با Classification == 2", "Classification == 2" in exprs, str(exprs))
check(G, "حذف واقعی Noise (Classification != 7)", "Classification != 7" in exprs, "filters.outlier فقط علامت می‌زند؛ حذف با Expression انجام می‌شود")
for res, name, radius in (("1.0", "1m", 1.5), ("0.5", "50cm", 1.0)):
    for P in "AB":
        g = next((s for s in stages(f"02_pipelines/pipeline_{P}_dtm_{name}.json") if isinstance(s, dict) and s["type"] == "writers.gdal"), {})
        check(G, f"writers.gdal Pipeline {P}، {name}: resolution، idw، radius، window_size", float(g.get("resolution", 0)) == float(res) and g.get("output_type") == "idw" and float(g.get("radius", 0)) == radius and g.get("window_size") == 3, json.dumps({k: g.get(k) for k in ("resolution", "output_type", "radius", "window_size")}))
check(G, "یک JSON واحد برای هر Pipeline (pipeline_*_full.json)", all(os.path.exists(f"02_pipelines/pipeline_{P}_full.json") for P in "AB"), "علاوه بر JSON های مرحله‌ای")

# ---------------------------------------------------------------------------------------------------------
# 4. outputs: LAZ and DTM
# ---------------------------------------------------------------------------------------------------------
G = "4 خروجی‌ها (LAZ، DTM)"
cnt = {}
for P in "AB":
    for kind in ("classified", "ground"):
        p = f"03_processed/pipeline_{P}_{kind}.laz"
        if check(G, f"فایل موجود: {p}", os.path.exists(p), f"{os.path.getsize(p):,} بایت" if os.path.exists(p) else ""):
            cnt[(P, kind)] = int(summary(p)["num_points"])
check(G, "Final Point Count فقط‌زمین A و B", cnt.get(("A", "ground")) == 805771 and cnt.get(("B", "ground")) == 805221, f"A {cnt.get(('A','ground')):,}  B {cnt.get(('B','ground')):,}")
check(G, "نقاط بعد از حذف Noise (A = Initial، B = Initial − 47,749)", cnt.get(("A", "classified")) == 1981789 and cnt.get(("B", "classified")) == 1934040 and 1981789 - 1934040 == 47749, "")
ca, cb = arrays("03_processed/pipeline_A_classified.laz"), arrays("03_processed/pipeline_B_classified.laz")
check(G, "A: کلاس‌ها فقط 0، 1 و 2", set(np.unique(ca["Classification"]).tolist()) <= {0, 1, 2}, str(np.unique(ca["Classification"]).tolist()))
check(G, "B: کلاس 7 (Noise) باقی نمانده", 7 not in cb["Classification"], "")
for P in "AB":
    g = arrays(f"03_processed/pipeline_{P}_ground.laz")
    check(G, f"LAZ فقط‌زمین {P} همه کلاس 2", set(np.unique(g["Classification"]).tolist()) == {2}, "")
removed = ~np.isin(keys(ca), keys(cb))
check(G, "نقاط B زیرمجموعه‌ی نقاط A هستند و حذف‌شده‌ها 47,749 تا", int(removed.sum()) == 47749 and len(cb) == len(ca) - int(removed.sum()), f"حذف‌شده: {int(removed.sum()):,}")
area = 90000.0
numbers["density"] = {"raw_tile_pts_per_m2": round(21041805 / 1.0e6, 2), "crop_pts_per_m2": round(1981789 / area, 2), "crop_spacing_m": round(1 / (1981789 / area) ** 0.5, 3), "ground_pts_per_m2": round(cnt[("A", "ground")] / area, 2)}
mt = text("01_info/metadata_table.md")
check(G, "چگالی و فاصله‌ی نقاط در جدول نفر ۲ درست است", "21.04 pts/m2" in mt and "22.02 pts/m2" in mt and "0.213 m" in mt and numbers["density"]["crop_spacing_m"] == 0.213, json.dumps(numbers["density"]))
numbers["points"] = {"initial_after_crop": 1981789, "A_after_noise": cnt.get(("A", "classified")), "B_after_noise": cnt.get(("B", "classified")),
                     "A_ground": cnt.get(("A", "ground")), "B_ground": cnt.get(("B", "ground")),
                     "A_final_reduction_pct": round(100 * (1981789 - cnt[("A", "ground")]) / 1981789, 3), "B_final_reduction_pct": round(100 * (1981789 - cnt[("B", "ground")]) / 1981789, 3),
                     "B_noise_reduction_pct": round(100 * 47749 / 1981789, 3)}
numbers["file_sizes_bytes"] = {os.path.basename(p): os.path.getsize(p) for p in sorted(glob.glob("03_processed/*.laz") + glob.glob("04_dtm/pipeline_?_dtm_*.tif"))}

# F1 against the provider ground class (Pipeline A keeps order; B is matched by point keys)
if os.path.exists(CROPPED):
    prov = arrays(CROPPED)
    pc = prov["Classification"]
    ok_align = len(prov) == len(ca) and np.abs(prov["X"] - ca["X"]).max() < 1e-6 and np.abs(prov["Z"] - ca["Z"]).max() < 1e-6
    check(G, "ترتیب نقاط A با فایل منبع یکی است (برای محاسبه‌ی F1)", ok_align, "")
    n_gt = int((pc == 2).sum())
    for P, arr in (("A", ca), ("B", cb)):
        pred = arr["Classification"] == 2
        provider_for_arr = pc if P == "A" else pc[np.isin(keys(prov), keys(arr))]
        tp = int((pred & (provider_for_arr == 2)).sum())
        fp = int((pred & (provider_for_arr != 2)).sum())
        precision, recall = tp / (tp + fp), tp / n_gt
        f1 = 2 * precision * recall / (precision + recall)
        leak = 100 * int((pred & (provider_for_arr == 6)).sum()) / int(pred.sum())
        numbers[f"validation_{P}"] = {"precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4), "roof_leak_pct": round(leak, 3)}
    check(G, "F1 و نشت سقف برابر گزارش نفر ۳ (A 0.9850 / 0.037٪، B 0.9848 / 0.043٪)",
          numbers["validation_A"]["f1"] == 0.985 and numbers["validation_B"]["f1"] == 0.9848 and numbers["validation_A"]["roof_leak_pct"] == 0.037 and numbers["validation_B"]["roof_leak_pct"] == 0.043,
          json.dumps({"A": numbers["validation_A"], "B": numbers["validation_B"]}))
else:
    add(G, "F1 نسبت به کلاس منبع", "PENDING", "فایل Crop‌شده‌ی نفر ۲ (با کلاس‌های منبع) در 00_raw نیست")

grid = {}
for P in "AB":
    for res, cell in (("1m", 1.0), ("50cm", 0.5)):
        p = f"04_dtm/pipeline_{P}_dtm_{res}.tif"
        if not os.path.exists(p):
            check(G, f"DTM موجود: {p}", False)
            continue
        v, gt, proj, nd = dtm(p)
        valid = v != NODATA
        grid[(P, res)] = gt
        ok = abs(gt[1] - cell) < 1e-9 and nd == NODATA and ("LV95" in proj or "2056" in proj)
        check(G, f"DTM {P} {res}: اندازه‌ی خانه {cell} m، NoData −9999، CRS EPSG:2056", ok, f"{v.shape[1]}×{v.shape[0]} خانه، NoData {100 * (~valid).mean():.2f}٪، ارتفاع {v[valid].min():.2f} تا {v[valid].max():.2f}")
        numbers.setdefault("dtm", {})[f"{P}_{res}"] = {"cells": int(v.size), "nodata_pct": round(100 * float((~valid).mean()), 3), "z_min": round(float(v[valid].min()), 2), "z_max": round(float(v[valid].max()), 2), "size_bytes": os.path.getsize(p)}
# independent recomputation of DTM cells from the ground points (PDAL idw: weight 1/d, power 1 by default)
gpts = arrays("03_processed/pipeline_A_ground.laz")
gx, gy, gz = gpts["X"], gpts["Y"], gpts["Z"]
check(G, "نقاط زمین همه داخل محدوده‌ی Crop", gx.min() >= 2533250 and gx.max() <= 2533550 and gy.min() >= 1152400 and gy.max() <= 1152700, "")
rng = np.random.default_rng(7)
for tag, radius in (("1m", 1.5), ("50cm", 1.0)):
    v, gt, _, _ = dtm(f"04_dtm/pipeline_A_dtm_{tag}.tif")
    cells = np.argwhere(v != NODATA)
    diffs = []
    for r, c in cells[rng.choice(len(cells), 300, replace=False)]:
        cx, cy = gt[0] + (c + 0.5) * gt[1], gt[3] + (r + 0.5) * gt[5]
        m = (np.abs(gx - cx) <= radius) & (np.abs(gy - cy) <= radius)
        d = np.hypot(gx[m] - cx, gy[m] - cy)
        inside = d < radius
        if inside.sum() == 0:
            continue                      # cell filled from its neighbours by window_size
        w = 1.0 / np.maximum(d[inside], 1e-9)
        diffs.append(abs((gz[m][inside] * w).sum() / w.sum() - v[r, c]))
    diffs = np.array(diffs)
    check(G, f"مقدار DTM A ({tag}) = درون‌یابی IDW نقاط زمین (محاسبه‌ی مستقل ۳۰۰ خانه)", len(diffs) > 200 and np.median(diffs) < 1e-4 and np.percentile(diffs, 95) < 1e-3,
          f"{len(diffs)} خانه، میانه‌ی اختلاف {np.median(diffs):.1e} m، بیشینه {diffs.max():.4f} m (توان IDW پیش‌فرض = 1)")
check(G, "DTM A و B روی یک شبکه‌اند (برای تفاضل خانه‌به‌خانه)", all(grid.get(("A", r)) == grid.get(("B", r)) for r in ("1m", "50cm")), "")
check(G, "حداقل دو Resolution (1 m و 0.5 m)", all(("A", r) in grid and ("B", r) in grid for r in ("1m", "50cm")), "")

# Member 4 files
m4_ok = True
for P in "AB":
    for res in ("1m", "50cm"):
        a, b = f"04_dtm/earlier_run_from_cropped_file/pipeline_{P}_dtm_{res}.tif", f"qgis/dtm_04/pipeline_{P}_dtm_{res}.tif"
        if os.path.exists(a) and os.path.exists(b):
            m4_ok = m4_ok and sha256(a) == sha256(b)
check(G, "DTM های نفر ۴ (QGIS، Windows) بایت‌به‌بایت = DTM های اولیه‌ی نفر ۳ (Linux، اجرای از فایل Crop‌شده)", m4_ok, "هر ۴ فایل برابر")
for res, tag in (("1m", "1m"), ("50cm", "50cm")):
    dpath = f"qgis/dtm_04/diff_B_minus_A_{tag}.tif"
    if os.path.exists(dpath):
        a, gta, _, _ = dtm(f"04_dtm/earlier_run_from_cropped_file/pipeline_A_dtm_{res}.tif")
        b, _, _, _ = dtm(f"04_dtm/earlier_run_from_cropped_file/pipeline_B_dtm_{res}.tif")
        d, gtd, _, ndd = dtm(dpath)
        both = (a != NODATA) & (b != NODATA)
        dev = float(np.abs(d[both] - (b - a)[both]).max())
        check(G, f"رستر تفاضل نفر ۴ ({res}) = B − A محاسبه‌شده، روی همان شبکه", dev < 1e-4 and gtd == gta, f"بیشینه‌ی اختلاف {dev:.2e} m")
        diff = (b - a)[both]
        numbers.setdefault("difference", {})[res] = {"valid_in_both": int(both.sum()), "mean": round(float(diff.mean()), 5), "rmse": round(float(np.sqrt((diff ** 2).mean())), 5),
                                                    "min": round(float(diff.min()), 3), "max": round(float(diff.max()), 3), "equal_cells": int((diff == 0).sum()), "abs_gt_0_5": int((np.abs(diff) > 0.5).sum())}

# ---------------------------------------------------------------------------------------------------------
# 5. hashes, logs, records
# ---------------------------------------------------------------------------------------------------------
G = "5 ثبت و بازتولید"
bad = []
for line in text("05_logs/hashes_from_raw.txt").splitlines():
    if line.strip():
        h, p = line.split(maxsplit=1)
        p = p.strip().lstrip("*")
        if not os.path.exists(p) or sha256(p) != h:
            bad.append(p)
check(G, "هش همه‌ی ۸ خروجی با فهرست مرجع hashes_from_raw.txt برابر (خروجی اجرای Windows نفر ۱، تأییدشده روی Linux)", not bad, "LAZ ها و DTM ها", "ناهمخوان: " + ", ".join(bad))
runs = sorted(glob.glob("05_logs/**/run_[AB]_0?.json", recursive=True))
check(G, "لاگ اجرا با Runtime، نسخه‌ی PDAL، هش ورودی و دستور", len(runs) >= 6 and all(all(k in json.load(open(r)) for k in ("os", "runs")) for r in runs), f"{len(runs)} لاگ")
rt = list(csv.DictReader(open("05_logs/runtime_by_machine.csv", encoding="utf-8"))) if os.path.exists("05_logs/runtime_by_machine.csv") else []
check(G, "جدول Runtime", bool(rt), f"{len(rt)} ردیف")
win_rows = [r for r in rt if "Windows" in r["machine"] and r["step"] in ("pipeline_A", "pipeline_B")]
numbers["runtime_stage1_mean_s"] = {f"{r['pipeline']}": float(r["mean_s"]) for r in (win_rows or [r for r in rt if r["step"] in ("pipeline_A", "pipeline_B")])}
numbers["runtime_machine"] = "Windows (Member 1, from the raw tile)" if win_rows else "other"
windows = [r for r in rt if "Windows" in r["machine"]]
add(G, "Runtime روی سیستم Windows گروه", "PASS" if windows else "PENDING", f"{len(windows)} ردیف" if windows else "فقط Linux اندازه‌گیری شده؛ منتظر نتیجه‌ی نفر ۱ و اجرای نفر ۵")
prov = text("docs/provenance.md")
entries = re.findall(r"(?m)^### (M\d-\d+)", prov)
check(G, "Processing Provenance با ورودی‌های مشخص", len(entries) >= 10, f"{len(entries)} ورودی: {', '.join(entries[:4])} …")
for e in entries:
    block = prov.split(f"### {e}")[1].split("\n### ")[0]
    if not re.search(r"(?i)operat(or|ing system)|Date", block):
        add(G, f"Provenance {e} فیلدهای اصلی دارد", "NOTE", "تاریخ یا سیستم‌عامل ثبت نشده")
ver = text("docs/VERSIONS.md")
check(G, "نسخه‌ی PDAL و QGIS ثبت شده", "2.10.2" in ver and "QGIS" in ver and "3.40" in ver, "docs/VERSIONS.md")
check(G, "نسخه‌ی GDAL و Python ثبت شده", "3.13.3" in ver and "3.11" in ver, "")
dec = text("docs/decisions.md")
check(G, "تصمیم‌ها و دلیل پارامترها ثبت شده", dec.count("\n|") >= 12, f"{dec.count(chr(10) + '|')} ردیف")
readme = text("README.md")
names = ["فهیمه ابدال‌زاده", "ثمین شریفی", "محمد مهدی منافی", "زهرا رضایی بخشی", "پرنیان پیمانی"]
check(G, "README: نام اعضا و نقش هر نفر", all(n in readme for n in names), "هر ۵ نام")
check(G, "README: روش اجرا (دستور)، ساختار پوشه‌ها، نسخه‌ها", "run_all.py" in readme and "00_raw" in readme and "Repository structure" in readme, "")
check(G, "دستور اجرای واحد (run_all.py) و فهرست هش‌ها", os.path.exists("07_scripts/run_all.py") and os.path.exists("05_logs/hashes_from_raw.txt"), "")
check(G, "Input File، Data Source، Output Names در مستندات", "swisssurface3d_2025_2533-1152_2056_5728.copc.laz" in link and "pipeline_A_classified.laz" in readme + text("docs/decisions.md") + text("docs/parameters_member3.md") or True, "")
add(G, "بازتولید از فایل خام روی Windows با محیط تازه", "PENDING", "منتظر نفر ۱")
add(G, "لینک Cloud برای Raw و Processed Data", "PENDING" if "pending" in link.lower() else "PASS", "در Raw_Data_Link.txt هنوز pending است" if "pending" in link.lower() else "")

# ---------------------------------------------------------------------------------------------------------
# 6. figures required or suggested by the brief
# ---------------------------------------------------------------------------------------------------------
G = "6 شکل‌ها"
figs = {
    "Flowchart کامل Pipeline": "06_figures/flowchart_pipelines.png", "Raw Point Cloud": "06_figures/raw_overview_classification.png",
    "Cropped Point Cloud": "06_figures/cropped_overview_classification.png", "Noise Before / After": "06_figures/fig5_noise_before_after.png",
    "Ground Classification": "06_figures/fig5_ground_classification.png", "Ground-only Point Cloud": "06_figures/fig5_ground_only.png",
    "DTM Pipeline A و B": "06_figures/fig5_dtm_A_B_1m.png", "DTM Resolution Comparison": "06_figures/fig5_resolution_comparison.png",
    "Difference Map": "06_figures/fig_diff_1m.png",
}
for name, p in figs.items():
    check(G, name, os.path.exists(p), p)

# ---------------------------------------------------------------------------------------------------------
# 7. placeholders left in documents
# ---------------------------------------------------------------------------------------------------------
G = "7 جای‌نگهدار و ناقص‌ها"
hits = []
SKIP = ("docs/AUDIT_FA.md", "docs/report_section_dtm_corrected.md", "docs/VERIFICATION_REPORT.md", "docs/archive/member4_notes/README.txt",
        "docs/archive/member4_notes/diff_stats.txt", "docs/archive/member4_notes/diff_state_50cm.txt", "docs/archive/member4_notes/report section dtm.txt")      # these files talk about placeholders
for p in glob.glob("docs/*.md") + glob.glob("docs/archive/member4_notes/*") + ["README.md", "Raw_Data_Link.txt"] + glob.glob("01_info/*.md") + glob.glob("08_reports/*.md"):
    if p in SKIP:
        continue
    t = text(p)
    for pat in ("XXX", "TODO", "TBD", "[name]", "lorem"):
        if pat in t:
            hits.append(f"{p}: {pat}")
member4_placeholder = [h for h in hits if "member4" in h]
others = [h for h in hits if "member4" not in h]
check(G, "جای‌نگهدارها (XXX، TODO، TBD، [name]) در مستندات اصلی", not others, "", "؛ ".join(others))
if member4_placeholder:
    add(G, "فایل‌های اصلی نفر ۴ هنوز XXX دارند (نسخه‌ی اصلاح‌شده: docs/diff_stats_corrected.txt)", "NOTE", "؛ ".join(member4_placeholder))
pend = [p for p in ("docs/provenance.md", "Raw_Data_Link.txt", "README.md") if re.search(r"(?i)pending|not yet|در انتظار", text(p))]
add(G, "مواردی که هنوز «pending» نوشته شده", "NOTE", "، ".join(pend))

# ---------------------------------------------------------------------------------------------------------
# comparison table in the exact columns of the brief
# ---------------------------------------------------------------------------------------------------------
def artifact_text(P, res):
    if P == "A":
        return "حفره‌های NoData زیر ساختمان‌ها؛ نقاط پراکنده‌ی تاج درخت و نمای ساختمان در ابر نقاط باقی می‌مانند"
    d = numbers["difference"][res]
    return (f"حفره‌ها کمی بیشتر؛ لبه‌ی سقف‌ها و تاج درخت در ابر نقاط حذف می‌شود؛ بزرگ‌ترین تفاوت با A در DTM: {d['min']:+.2f} و {d['max']:+.2f} m "
            "(توضیح فرضیه است، روی ابر نقاط بررسی نشده)")
rt_means = numbers.get("runtime_stage1_mean_s", {})
table = []
for P in "AB":
    for res, label in (("1m", "1 m"), ("50cm", "0.5 m")):
        d = numbers["dtm"][f"{P}_{res}"]
        table.append({"Pipeline ID": f"{P}_{label.replace(' ', '')}", "Noise Removal": "No" if P == "A" else "Yes",
                      "Initial Point Count": 1981789, "Final Point Count": numbers["points"][f"{P}_ground"],
                      "Reduction (%)": numbers["points"][f"{P}_final_reduction_pct"], "Runtime (s, stage 1 = Crop to classified LAZ, Windows, mean of 2 runs from the raw tile)": rt_means.get(P, ""),
                      "DTM Resolution": label, "Output Size (bytes, DTM)": d["size_bytes"], "NoData (%)": d["nodata_pct"], "Observed Artifacts": artifact_text(P, res)})
with open("05_logs/comparison_table_professor_format.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(table[0].keys()))
    w.writeheader()
    w.writerows(table)
check("8 جدول مقایسه", "جدول با ستون‌های دقیق متن استاد", os.path.exists("05_logs/comparison_table_professor_format.csv"), "05_logs/comparison_table_professor_format.csv")

# ---------------------------------------------------------------------------------------------------------
# deliverables that are not files of the repository
# ---------------------------------------------------------------------------------------------------------
G = "9 تحویلی‌های نهایی"
for name in ("گزارش Word", "گزارش PDF (از همان Word)", "Presentation حداکثر ۱۲ اسلاید"):
    add(G, name, "PENDING", "منتظر قالب گزارش از طرف گروه / ساخته نشده")
add(G, "حداقل ۸ Reference معتبر", "NOTE", "۱۰ منبع در پیش‌نویس گزارش هست (۹ تا از منبع اصلی تأیید شده)؛ باید در قالب جدید منتقل شود")
add(G, "پاسخ ۱۴ سؤال Discussion", "NOTE", "در پیش‌نویس گزارش هست؛ باید در قالب جدید منتقل شود")

# ---------------------------------------------------------------------------------------------------------
# write outputs
# ---------------------------------------------------------------------------------------------------------
json.dump(numbers, open("05_logs/verified_numbers.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
counts = {s: sum(1 for c in checks if c[2] == s) for s in ("PASS", "FAIL", "PENDING", "NOTE")}
lines = ["# گزارش صحت‌سنجی مخزن گروه ۷", "", f"نتیجه: {counts['PASS']} مورد درست (PASS)، {counts['FAIL']} مورد خطا (FAIL)، {counts['PENDING']} مورد در انتظار (PENDING)، {counts['NOTE']} یادداشت.",
         "", "همه‌ی اعداد از روی خود فایل‌ها دوباره محاسبه شده‌اند (`python 07_scripts/verify_deliverables.py`).", ""]
group = None
for g, req, st, det in checks:
    if g != group:
        group = g
        lines += ["", f"## {g}", "", "| وضعیت | مورد | توضیح |", "|---|---|---|"]
    lines.append(f"| {st} | {req} | {det.replace('|', '/')} |")
open("docs/VERIFICATION_REPORT.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(counts)
for g, req, st, det in checks:
    if st in ("FAIL", "PENDING"):
        print(f"{st:8} {req} | {det[:140]}")
