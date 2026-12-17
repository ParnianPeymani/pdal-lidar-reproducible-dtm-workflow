# Automated and Reproducible LiDAR Processing with PDAL

**Effect of noise removal on ground classification and DTM generation (swissSURFACE3D, EPFL campus, Lausanne)**

A fully scripted PDAL workflow that turns a raw airborne LiDAR tile into a classified point cloud, a ground-only point cloud and digital terrain models (DTM, 1 m and 0.5 m), in two variants: **Pipeline A** without and **Pipeline B** with noise removal. The repository records everything needed to repeat the work (parameters, versions, checksums, logs) and the checks that show it does repeat.

**Research question.** Why is a coded, versioned and repeatable workflow more reproducible for LiDAR research than manual processing in a GUI?

## Interactive geoportal
**https://parnianpeymani.github.io/pdal-lidar-reproducible-dtm-workflow/portal/lidar-geoportal.html**

A small web map (GitHub Pages) with two parts: **Layers** (DTM of Pipelines A and B at 1 m and 0.5 m, hillshade, A − B difference, a sample of the classified point cloud, the points removed by the noise filter, and a rotatable 3D view of the point cloud with a button back to 2D) and a **chatbot** with preset questions whose answers are written from the data of the page (works offline, no external AI). Source: `portal/lidar-geoportal.html`.

## Data
swisstopo swissSURFACE3D, tile 2533-1152 (1 km × 1 km, EPFL area), EPSG:2056 (CH1903+ / LV95), heights LN02 (EPSG:5728, metre), 21,041,805 points. The raw file is not stored in Git: see `Raw_Data_Link.txt` (link, citation, checksum) and `00_raw/README.txt`. Data source: Federal Office of Topography swisstopo, free geodata, attribution required.

## Workflow
```
Raw LiDAR → Crop (300 m × 300 m) → [Noise removal: filters.outlier + remove class 7 (Pipeline B only)]
          → Ground classification (filters.smrf) → classified LAZ → Ground extraction (Classification == 2) → ground LAZ → DTM (writers.gdal, IDW, 1 m and 0.5 m)
```
Parameters and reasons: `docs/decisions.md`, `docs/parameters_member3.md`. Flowchart: `06_figures/flowchart_pipelines.png`.

## Key results (all recomputed from the files, `05_logs/verified_numbers.json`)
| | Pipeline A | Pipeline B |
|---|---|---|
| Points after crop | 1,981,789 | 1,981,789 |
| Points after noise removal | 1,981,789 | 1,934,040 (−2.41 %) |
| Ground points (final) | 805,771 | 805,221 |
| F1 of ground vs provider class | 0.9850 | 0.9848 |
| Stage 1 runtime, Windows, raw tile, mean of 2 runs | 17.6 s | 44.7 s |
| DTM NoData 1 m / 0.5 m | 17.48 % / 24.68 % | 17.82 % / 24.99 % |

DTM B − A: 87.8 % (1 m) and 93.6 % (0.5 m) of the cells are exactly equal, RMSE 0.076 m and 0.066 m. On this dataset (no noise class to begin with) noise removal removed mostly tree crowns and building facades and did not improve the ground surface.

## Reproducibility
- Same files, same commands: all 8 outputs (4 LAZ, 4 GeoTIFF) are **byte-identical on Windows and on Linux**, starting from the raw tile (PDAL 2.10.2, GDAL 3.13.3). Checksums: `05_logs/hashes_from_raw.txt`.
- A different input file of the same points (raw tile versus cropped file) gives the same points and classes but other file hashes and DTM values that differ by up to 0.1 m in a few percent of the cells, because points lie exactly on the IDW radius (`05_logs/param_tests/idw_radius_ties_m5.csv`). `run_all.py` therefore also compares numbers when hashes differ.
- Full audit of the repository against the project brief: `docs/VERIFICATION_REPORT.md`, `docs/REQUIREMENTS_MATRIX.md`; provenance of every run: `docs/provenance.md`.

## Quick start
```bash
conda env create -f environment.yml
conda activate lidar
# put the raw tile in 00_raw/swisssurface3d_2533_1152_original.laz  (see Raw_Data_Link.txt)
python 07_scripts/run_all.py --runs 3        # whole workflow, hash check, tables, figures
python 07_scripts/verify_deliverables.py     # checks the repository against the project brief
```
Close QGIS before running on Windows. Existing outputs are backed up to `09_backup_<time>/` automatically.

## Repository structure
```text
.
├── README.md                  overview, quick start, link to the geoportal
├── Raw_Data_Link.txt          dataset link, citation, checksum
├── environment.yml            conda environment (Windows export, solved for win-64)
├── 00_raw/                    raw tile goes here (not in Git)
├── 01_info/                   pdal info outputs and dataset tables
├── 02_pipelines/              PDAL JSON files (final), *_full.json (single-file versions), earlier_version_member3/
├── 03_processed/              classified and ground-only LAZ (Pipelines A and B)
├── 04_dtm/                    final DTMs (1 m, 0.5 m); earlier_run_from_cropped_file/
├── 05_logs/                   run logs, runtime tables, hashes, parameter tests, verified numbers
├── 06_figures/                flowchart, point-cloud figures, DTM figures, charts
├── 07_scripts/                run_all.py, run_pipeline.py, collect_results.py, make_figures.py, idw_sweep.py,
│                              smrf_grid_sweep.py, idw_radius_ties.py, verify_deliverables.py, compare_to_reference.py, ...
├── 08_reports/                report draft (final_report_fa.md)
├── qgis/                      QGIS project (project.qgz) with hillshade, slope and difference layers
└── docs/                      VERSIONS.md, provenance.md, decisions.md, VERIFICATION_REPORT.md, REQUIREMENTS_MATRIX.md, audit, archive/
```

## Team
| Member | Name | Role |
|---|---|---|
| 1 | فهیمه ابدال‌زاده | Project manager and reproducibility lead |
| 2 | ثمین شریفی | Data lead |
| 3 | محمد مهدی منافی | Pipeline engineer |
| 4 | زهرا رضایی بخشی | Raster / GIS lead |
| 5 | پرنیان پیمانی | Analyst and report lead |

Supervisor: Dr. Alireza Sharifi (دکتر علیرضا شریفی).

## Status
Open: shared cloud link for raw and processed data; recreating the conda environment on a fresh machine; at least 3 runtime repetitions on the group machines; Word/PDF report and presentation.
