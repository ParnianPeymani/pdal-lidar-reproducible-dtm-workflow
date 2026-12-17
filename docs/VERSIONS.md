# Software Versions and Environment Information

## 1. Operating System

- Operating System: Windows 11 Version 24H2

## 2. Conda Processing Environment

- Environment Name: lidar
- Package Channel: conda-forge
- Python: 3.11.18
- PDAL: 2.10.2
- Python-PDAL: 3.5.5
- GDAL: 3.13.3
- NumPy: 2.4.6

## 3. QGIS Environment

- QGIS Version: 3.40.15-Bratislava
- QGIS Code Revision: f68f1bf5
- Qt: 6.8.1
- Python: 3.12.12
- GDAL: 3.12.1
- PROJ: 9.7.1
- EPSG Registry: v12.029 (2025-10-03)
- GEOS: 3.14.1-CAPI-1.20.5
- SQLite: 3.50.4
- PDAL: 2.9.0
- SpatiaLite: 5.1.0
- QWT: 6.3.0
- QScintilla2: 2.14.1

## 4. Active QGIS Python Plugins

- DB Manager: 0.1.20
- GRASS Provider: 2.12.99
- MetaSearch: 0.3.6

## 5. Environment Notes

The Conda processing environment and the QGIS application use separate Python and geospatial library installations.

Therefore, their Python, GDAL, and PDAL versions are not expected to be identical.

The Conda environment is used for reproducible PDAL processing, while QGIS is used for visualization and spatial analysis.

## 6. Verification Status

- Conda environment activation: Verified
- Python version: Verified
- PDAL command-line version: Verified
- GDAL command-line version: Verified
- Python PDAL and NumPy imports: Verified
- QGIS version and libraries: Recorded from QGIS About dialog
- Fresh environment recreation test: Pending
- Full pipeline reproduction from raw tile on existing Windows lidar environment (2026-12-14): Verified

---

## 7. Versions recorded by other members (added by Member 5, 2026-12-10)

| Component | Version | Machine | Recorded by / source |
|---|---|---|---|
| PDAL | 2.10.2 (Release build) | Windows 11 Enterprise 10.0.26200 | Member 2, `01_info/info_full.json` |
| PDAL | 2.10.2 (git-version 21d285) | Linux container | Member 3, `05_logs/run_A_01.json` |
| PDAL | 2.10.2 (git-version 11cc07, conda-forge) | Linux container | Member 5 with AI assistance, provenance M5-002 and M5-006 |
| GDAL | 3.13.3 | Windows | Member 4, `sha256_dtm.txt` |
| QGIS | **3.12.2** | Windows | Member 4, `diff_stats.txt` (see note below) |

**QGIS versions (resolved).** Member 1 records QGIS 3.40.15 (his own installation). Member 4's QGIS project file (`project.qgz`) was saved
with QGIS **3.12.2** (version attribute "3.12.2-București"), which confirms the number in his statistics file. The figures and difference
rasters of the report were made by Member 4, so 3.12.2 is the version that counts for them; 3.40.15 only describes Member 1's machine.
Both are used for visualization only; all processing was done with PDAL 2.10.2.

## 8. Notes on `environment.yml` (review and fixes by Member 5, 2026-12-10)

- The file is a real export from Member 1's Windows machine (it contains Windows-only packages such as `vc14_runtime` and `ucrt`), so it can only
  recreate the environment on Windows. Member 1's original file is kept as `docs/environment_member1_original.yml`.
- **Change 1:** the pip entry `pdal==3.5.5` was removed. `python-pdal=3.5.5` is already installed by conda and both provide the same Python module,
  so the second installation was redundant and could fail on Windows (pip would have to build it).
- **Change 2:** `matplotlib` was added (unpinned). `07_scripts/run_all.py` needs it for the figures. `gdal` (with the Python module `osgeo`),
  `numpy` and `python-pdal` were already in the file.
- **Check done:** `conda create --dry-run --platform win-64 -f environment.yml` (micromamba, conda-forge) solves without conflict:
  Python 3.11.18, PDAL (libpdal-core) 2.10.2, python-pdal 3.5.5, GDAL 3.13.3, NumPy 2.4.6, matplotlib 3.11.2.
  A dry run only proves that the packages exist and fit together; it does not install them.
- **Still untested (Member 1's own status "Pending"):** really creating the environment on a fresh Windows machine and running the pipeline from the raw data.
