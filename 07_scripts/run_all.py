#!/usr/bin/env python3
"""
run_all.py  (Member 5, merged with the improvements of Member 1)

One command for the whole workflow, from the project root, inside the `lidar` conda environment (Windows, Linux or macOS):

    python 07_scripts/run_all.py                  # raw tile in 00_raw/, one run of each pipeline
    python 07_scripts/run_all.py --runs 3         # three repetitions per pipeline (for runtime)
    python 07_scripts/run_all.py --skip-sweep     # skip the 30-DTM IDW sweep (saves a few minutes)
    python 07_scripts/run_all.py --input 00_raw/input_cropped_by_member2.laz   # the cropped file of Member 2

Steps
  1. check the software and record the versions that are really installed (05_logs/versions_observed.txt;
     an older file is kept as versions_observed_<time>.txt)
  2. check the SHA-256 of the input (raw tile or cropped file)
  3. copy the existing outputs to 09_backup_<time>/ (so nothing of an earlier run is lost; --no-backup skips this)
  4. run Pipeline A and Pipeline B: classified LAZ, ground LAZ and the DTMs, with 07_scripts/run_pipeline.py
  5. compare every output with the reference hashes (05_logs/hashes_from_raw.txt for the raw tile);
     if hashes differ, compare the numbers with 05_logs/reference_summary.json
  6. build the tables and charts (collect_results.py, idw_sweep.py, make_figures.py)

The run numbers of the logs continue after the existing ones (run_A_03.json, ...), so earlier logs are never overwritten.
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)

# pdal on the PATH (conda activate lidar); on Windows conda also <env>\Library\bin\pdal.exe
PDAL = shutil.which("pdal") or str(Path(sys.prefix) / "Library" / "bin" / "pdal.exe")

DEFAULT_INPUT = "00_raw/swisssurface3d_2533_1152_original.laz"
BOUNDS = "([2533250,2533550],[1152400,1152700])"
REFERENCE_HASHES = "05_logs/earlier_linux_member3/hashes_run4.txt"   # outputs of the first (cropped file) workflow, kept for history
REFERENCE_HASHES_RAW = "05_logs/hashes_from_raw.txt"                 # outputs of the final workflow made from the raw tile
RAW_SHA256 = "1d7929482b550f909734e58b277462d505c17e7471ad7ed13c578af0cebe9053"      # recorded by Member 2
CROPPED_SHA256 = "cf639eeb2c0e390d3754e9593eaace99351a6c210eb02cf159fe7c044c4a9f44"  # cropped file of Member 2


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def run(command):
    """Run a command, print it and stop the whole workflow if it fails."""
    print("\n$", subprocess.list2cmdline([str(x) for x in command]), flush=True)
    result = subprocess.run(command)
    if result.returncode != 0:
        sys.exit(f"Command failed with exit code {result.returncode}.\n"
                 "Hints: run from the project root inside the lidar environment; close QGIS or any program that has "
                 "a file of 03_processed/, 04_dtm/ or 05_logs/ open (Windows cannot overwrite open files).")


def preflight():
    """Stop early, with the exact install command, if something needed later is missing."""
    missing = []
    try:
        version = subprocess.run([PDAL, "--version"], capture_output=True, text=True, check=True).stdout
    except (FileNotFoundError, subprocess.CalledProcessError):
        sys.exit("pdal was not found. Run: conda activate lidar")
    for module, package in (("osgeo", "gdal"), ("matplotlib", "matplotlib"), ("numpy", "numpy")):
        try:
            __import__(module)
        except ImportError:
            missing.append(package)
    if missing:
        sys.exit("Missing Python packages: " + ", ".join(missing) +
                 "\nInstall with:  conda install -n lidar -c conda-forge gdal matplotlib numpy")
    print("Preflight successful.\n" + version.strip())


def record_versions():
    from osgeo import gdal
    pdal = subprocess.run([PDAL, "--version"], capture_output=True, text=True).stdout
    lines = [
        f"date: {datetime.datetime.now().astimezone().isoformat()}",
        f"os: {platform.platform()}",
        f"python: {sys.version.split()[0]}",
        "pdal: " + " ".join(l.strip() for l in pdal.splitlines() if l.strip() and set(l.strip()) != {"-"}),
        f"gdal (python bindings): {gdal.__version__}",
        f"conda_prefix: {sys.prefix}",
    ]
    target = Path("05_logs/versions_observed.txt")
    target.parent.mkdir(exist_ok=True)
    if target.exists():
        stamp = datetime.datetime.fromtimestamp(target.stat().st_mtime).strftime("%Y%m%d_%H%M%S")
        target.rename(target.with_name(f"versions_observed_{stamp}.txt"))      # keep the earlier record
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def check_input(path):
    """Compare the input with the checksums recorded by Member 2; returns 'raw', 'cropped' or None."""
    digest = sha256_of(path)
    known = {RAW_SHA256: "raw tile", CROPPED_SHA256: "cropped file of Member 2"}
    if digest in known:
        print(f"Input check: {path} is the {known[digest]} (SHA-256 identical to the recorded value)")
        return "raw" if digest == RAW_SHA256 else "cropped"
    print(f"Input check: WARNING, SHA-256 of {path} is not the raw tile or the cropped file recorded by Member 2:\n  {digest}")
    return None


def backup_existing_outputs():
    """Copy the outputs of earlier runs to 09_backup_<time>/ before they are overwritten."""
    folders = [d for d in ("03_processed", "04_dtm") if any(Path(d).glob("*.*"))]
    if not folders:
        return
    target = Path("09_backup_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
    for d in folders:
        shutil.copytree(d, target / d)
    print(f"Backup of the existing outputs: {target}/")


def next_run_number():
    """First run number that no log of 05_logs/ uses yet."""
    used = [int(m.group(1)) for p in glob.glob("05_logs/**/run_?_??.json", recursive=True)
            for m in [re.search(r"run_[AB]_(\d\d)\.json$", p)] if m]
    return (max(used) + 1) if used else 1


def numeric_comparison():
    """
    Used when the SHA-256 hashes differ. Compares point counts and DTM statistics with 05_logs/reference_summary.json.
    The hashes of LAZ files depend on the header of the input (point format, offsets) and the DTM values depend on the
    rounding of points that lie exactly on the IDW radius, so a different input or JSON can change hashes but not the numbers.
    """
    import numpy as np
    from osgeo import gdal
    gdal.UseExceptions()
    path = Path("05_logs/reference_summary.json")
    if not path.exists():
        print("No reference_summary.json, numeric comparison skipped.")
        return None
    ref = json.loads(path.read_text(encoding="utf-8"))
    tolerance = ref["tolerance_dtm_mean_m"]
    all_ok = True
    print("\nNumeric comparison with", path)
    for letter, entry in ref["pipelines"].items():
        for kind in ("classified", "ground"):
            laz = f"03_processed/pipeline_{letter}_{kind}.laz"
            info = subprocess.run([PDAL, "info", "--summary", laz], capture_output=True, text=True)
            if info.returncode:
                print("  BAD", laz)
                all_ok = False
                continue
            count = json.loads(info.stdout)["summary"]["num_points"]
            ok = count == entry[f"{kind}_points"]
            all_ok = all_ok and ok
            print(f"  {'OK ' if ok else 'BAD'} {laz}: {count} points (reference {entry[kind + '_points']})")
        for res, expected in entry["dtm"].items():
            tif = f"04_dtm/pipeline_{letter}_dtm_{res}.tif"
            dataset = gdal.Open(tif)
            values = dataset.GetRasterBand(1).ReadAsArray().astype("float64")
            nodata = dataset.GetRasterBand(1).GetNoDataValue()
            dataset = None
            valid = np.isfinite(values) if nodata is None else (values != nodata)
            ok = int(valid.sum()) == expected["valid_cells"] and abs(float(values[valid].mean()) - expected["mean_z"]) <= tolerance
            all_ok = all_ok and ok
            print(f"  {'OK ' if ok else 'BAD'} {tif}: {int(valid.sum())} valid cells, mean {values[valid].mean():.4f} m "
                  f"(reference {expected['valid_cells']}, {expected['mean_z']:.4f})")
    return all_ok


def compare_with_reference(reference_hashes):
    if not os.path.exists(reference_hashes):
        print("Reference hash list", reference_hashes, "not found, skipping comparison.")
        return
    all_identical = True
    print("\nHash comparison with", reference_hashes)
    for line in open(reference_hashes, encoding="utf-8"):
        if not line.strip():
            continue
        expected, name = line.split(maxsplit=1)
        name = name.strip().lstrip("*").replace("\\", "/")
        if not os.path.exists(name):
            print(f"  MISSING    {name}")
            all_identical = False
            continue
        same = sha256_of(name) == expected
        all_identical = all_identical and same
        print(f"  {'IDENTICAL' if same else 'DIFFERENT':<10} {name}")
    if all_identical:
        print("Result: all outputs identical to the reference run")
        return
    print("Result: some hashes differ from the reference run (different input file, JSON files or PDAL/GDAL versions).")
    equivalent = numeric_comparison()
    if equivalent:
        print("Result: the numbers agree with the reference (point counts and DTM statistics).")
    elif equivalent is False:
        print("Result: the numbers do NOT agree with the reference. Check the input file, the PDAL version and docs/VERSIONS.md.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=DEFAULT_INPUT, help="LAS/LAZ file to process")
    parser.add_argument("--runs", type=int, default=1, help="repetitions per pipeline")
    parser.add_argument("--first-run", type=int, default=None, help="number of the first run (default: the next free number)")
    parser.add_argument("--skip-sweep", action="store_true", help="do not run idw_sweep.py")
    parser.add_argument("--no-backup", action="store_true", help="do not copy the existing outputs to 09_backup_<time>/")
    args = parser.parse_args()
    if args.runs < 1:
        sys.exit("--runs must be at least 1.")
    if not os.path.exists(args.input):
        sys.exit(f"Input file not found: {args.input}")
    first = args.first_run if args.first_run is not None else next_run_number()
    for letter in "AB":
        for k in range(args.runs):
            if os.path.exists(f"05_logs/run_{letter}_{first + k:02d}.json"):
                sys.exit(f"05_logs/run_{letter}_{first + k:02d}.json already exists; choose another --first-run.")

    preflight()
    record_versions()
    input_kind = check_input(args.input)
    if not args.no_backup:
        backup_existing_outputs()

    for pipeline in ("A", "B"):
        for k in range(args.runs):
            run([sys.executable, "07_scripts/run_pipeline.py", pipeline, args.input, BOUNDS, f"{first + k:02d}"])

    compare_with_reference(REFERENCE_HASHES_RAW if input_kind == "raw" else REFERENCE_HASHES)
    run([sys.executable, "07_scripts/collect_results.py"])
    if not args.skip_sweep:
        run([sys.executable, "07_scripts/idw_sweep.py"])
    run([sys.executable, "07_scripts/make_figures.py"])
    print("\nWorkflow completed.")


if __name__ == "__main__":
    main()
