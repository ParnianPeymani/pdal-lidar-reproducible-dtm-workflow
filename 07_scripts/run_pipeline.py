
#!/usr/bin/env python3
"""Reproducible PDAL runner: classification, ground extraction and DTM."""

import sys
import os
import subprocess
import time
import hashlib
import platform
import datetime
import glob
import json
from pathlib import Path

if len(sys.argv) < 4:
    raise SystemExit(
        'Usage: python 07_scripts/run_pipeline.py A|B <input.laz> '
        '"([xmin,xmax],[ymin,ymax])" [run_no]'
    )

P = sys.argv[1].upper()
IN = sys.argv[2]
BOUNDS = sys.argv[3]
RUN = sys.argv[4] if len(sys.argv) > 4 else "01"

if P not in ("A", "B"):
    raise SystemExit("Pipeline must be A or B.")

import shutil
# pdal on the PATH (conda activate lidar), else the Windows conda location
PDAL = shutil.which("pdal") or str(Path(sys.prefix) / "Library" / "bin" / "pdal.exe")

if not Path(PDAL).is_file():
    raise SystemExit(f"PDAL executable not found: {PDAL}")

if not Path(IN).is_file():
    raise SystemExit(f"Input file not found: {IN}")

for d in ("03_processed", "04_dtm", "05_logs"):
    os.makedirs(d, exist_ok=True)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def run(cmd):
    start = time.perf_counter()
    result = subprocess.run(
        cmd, capture_output=True, text=True
    )
    elapsed = time.perf_counter() - start
    return result.returncode, elapsed, result.stdout + result.stderr


version_rc, _, version_output = run([PDAL, "--version"])
if version_rc:
    raise SystemExit("Could not read PDAL version:\n" + version_output)

log = {
    "date": datetime.datetime.now().astimezone().isoformat(),
    "os": platform.platform(),
    "pdal": version_output.strip().splitlines(),
    "input": IN,
    "input_sha256": sha(IN),
    "bounds": BOUNDS,
    "runs": []
}

stages = [
    (
        f"02_pipelines/pipeline_{P}.json",
        [
            f"--readers.las.filename={IN}",
            f"--filters.crop.bounds={BOUNDS}"
        ]
    ),
    (
        f"02_pipelines/pipeline_{P}_ground.json",
        []
    )
]

stages += [
    (j, [])
    for j in sorted(
        glob.glob(f"02_pipelines/pipeline_{P}_dtm_*.json")
    )
]


for js, extra in stages:
    if not Path(js).is_file():
        raise SystemExit(f"Pipeline file not found: {js}")

    meta = (
        f"05_logs/run_{P}_{RUN}_"
        f"{Path(js).stem}_meta.json"
    )

    cmd = [PDAL, "pipeline", js] + extra + [
        "--metadata", meta
    ]

    rc, elapsed, output = run(cmd)

    log["runs"].append({
        "pipeline": js,
        "pipeline_sha256": sha(js),
        "command": subprocess.list2cmdline(cmd),
        "exit_status": rc,
        "runtime_s": round(elapsed, 3)
    })

    print(js, "exit", rc, f"{elapsed:.2f}s")

    if rc:
        print(output)
        break


log_path = f"05_logs/run_{P}_{RUN}.json"

with open(log_path, "w", encoding="utf-8") as f:
    json.dump(log, f, indent=2, ensure_ascii=False)

print("Log saved:", log_path)

if any(item["exit_status"] != 0 for item in log["runs"]):
    raise SystemExit("Pipeline execution failed.")

print("All pipeline stages completed successfully.")
