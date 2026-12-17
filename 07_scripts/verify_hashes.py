#!/usr/bin/env python3
"""Compare SHA-256 of the output files with a reference list (sha256sum format).
Usage (project root, after running run_pipeline.py A and B):
    python 07_scripts/verify_hashes.py 05_logs/hashes_run4.txt
Prints OK / DIFFERENT / MISSING per file. LAZ/GeoTIFF bytes can legitimately differ between
PDAL/GDAL versions; if so, compare point counts and statistics instead and note the versions."""
import sys, hashlib, os
ok = True
for line in open(sys.argv[1]):
    if not line.strip(): continue
    ref, path = line.split(None, 1); path = path.strip().lstrip("*")
    if not os.path.exists(path): print("MISSING  ", path); ok = False; continue
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("OK       " if h == ref else "DIFFERENT", path); ok &= (h == ref)
print("ALL IDENTICAL" if ok else "SOME FILES DIFFER")
