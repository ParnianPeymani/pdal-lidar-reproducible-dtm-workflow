# Processing provenance log

Add one entry for every meaningful processing run.

## Run template

* Run ID:
* Date/time and timezone:
* Operator:
* Git commit:
* Operating system:
* PDAL version:
* Input file:
* Input SHA-256:
* Pipeline JSON:
* Command:
* Parameters / overrides:
* Output file(s):
* Exit status:
* Runtime:
* Initial point count:
* Final point count:
* Notes / anomalies:

\---

## Entries

### M2-001: pdal info (full)

* Run ID: M2-001
* Date/time and timezone: 2026-11-15T21:49:45+03:30 (the "now" value stored in info_full.json), Asia/Tehran
* Operator: Samin Sharifi (Member 2)
* Git commit: pending
* Operating system: Windows 11 Enterprise 10.0.26200
* PDAL version: 2.10.2
* Input file: 00_raw/swisssurface3d_2533_1152_original.laz
* Input SHA-256: 1d7929482b550f909734e58b277462d505c17e7471ad7ed13c578af0cebe9053
* Pipeline JSON: none
* Command: pdal info 00_raw/swisssurface3d_2533_1152_original.laz --all
* Parameters / overrides: --all (full report: metadata, schema, statistics)
* Output file(s): 01_info/info_full.json
* Exit status: not recorded; output file created and counts verified
* Runtime: not recorded
* Initial point count: 21,041,805
* Final point count: not applicable
* Notes / anomalies: none recorded

### M2-002: crop

* Run ID: M2-002
* Date/time and timezone: 2026-11-15, exact run time not recorded (see notes), Asia/Tehran
* Operator: Samin Sharifi (Member 2)
* Git commit: pending
* Operating system: Windows 11 Enterprise 10.0.26200
* PDAL version: 2.10.2
* Input file: 00_raw/swisssurface3d_2533_1152_original.laz
* Input SHA-256: 1d7929482b550f909734e58b277462d505c17e7471ad7ed13c578af0cebe9053
* Pipeline JSON: none (pdal translate)
* Command: pdal translate 00_raw/swisssurface3d_2533_1152_original.laz 03_processed/swisssurface3d_2533_1152_cropped.laz crop --filters.crop.bounds="([2533250,2533550],[1152400,1152700])"
* Parameters / overrides: crop bounds ([2533250,2533550],[1152400,1152700]); other crop options left at their defaults
* Output file(s): 03_processed/swisssurface3d_2533_1152_cropped.laz; 01_info/info_cropped_summary.json
* Exit status: not recorded; output file created and counts verified
* Runtime: not recorded
* Initial point count: 21,041,805
* Final point count: 1,981,789
* Notes / anomalies: (1) File times in dir: info_cropped_summary.json 21:58, cropped .laz last modified 22:17. The .laz is newer than its summary, so the exact time of each run is not recorded. The point count in the summary is 1,981,789. (2) The output is a regular LAZ (LAS 1.4, point format 7, not COPC); PDAL added Red, Green and Blue dimensions that the input did not have.

### M3-001: parameter sweep
* Run ID: M3-001
* Date/time and timezone: 2026-11-19 ≈00:55–01:00 (UTC+03:30)
* Operator: Member 3 with AI assistance (Claude); results must be re-run and checked by the group
* Operating system: Linux (cloud container); PDAL 2.10.2; python-pdal, numpy
* Input file: 00_raw/input_cropped_by_member2.laz — SHA-256 cf639eeb2c0e390d3754e9593eaace99351a6c210eb02cf159fe7c044c4a9f44 (M2's cropped file, point format 7)
* Command: python 07_scripts/param_sweep.py 00_raw/input_cropped_by_member2.laz "([2533250,2533550],[1152400,1152700])"
* Output file(s): 05_logs/param_tests/outlier_sweep.csv, smrf_sweep.csv
* Exit status: 0; Notes: an extra sweep (slope 0.05/0.1, scalar 2.0, outlier flags per provider class) was run interactively; its numbers are quoted in decisions.md

### M3-002 … M3-007: Pipelines A and B, 3 repetitions each
* Run IDs: run_A_01..03, run_B_01..03 (JSON logs 05_logs/run_{A,B}_0{1,2,3}.json contain date, OS, PDAL version, input SHA-256, pipeline SHA-256, exact command, exit status, runtime)
* Pipeline JSON: 02_pipelines/pipeline_{A,B}.json, pipeline_{A,B}_dtm_{50cm,1m}.json
* Command: python 07_scripts/run_pipeline.py {A|B} 00_raw/input_cropped_by_member2.laz "([2533250,2533550],[1152400,1152700])" {01|02|03}
* Output file(s): 03_processed/pipeline_{A,B}_{classified,ground}.laz; 04_dtm/pipeline_{A,B}_dtm_{50cm,1m}.tif; 05_logs/results_member3.csv
* Initial / final point count: A 1,981,789 / 1,981,789; B 1,981,789 / 1,934,040
* Reproducibility check: a 4th run of A and B gave byte-identical LAZ and GeoTIFF files (SHA-256 list: 05_logs/hashes_run3.txt vs hashes_run4.txt) on the same machine
* Notes: runtimes are from a 2-core cloud container, preliminary; Member 5 should repeat on a team PC

### M3-008 … M3-010
* M3-008: three runs of 02_pipelines/pipeline_B_mult22.json (+ DTM JSONs), 2026-12-04, Linux cloud container, PDAL 2.10.2, input SHA-256 cf639eeb…9f44; logs 05_logs/run_B_mult22_0{1,2,3}.json; results 05_logs/results_B_mult22.csv. Operator: Member 3 with AI assistance.
* M3-009: verify_hashes.py against hashes_run4.txt for A and B outputs on the Linux container: ALL IDENTICAL.
* M3-010: **not performed.** Member 3's runs were all on the Linux container. The same outputs were reproduced independently by Member 5 (M5-002, M5-006, Linux) and the DTM stage was reproduced on Windows by Member 4. A run of the whole pipeline by a group member on Windows is still open (see M1 reproduction test in README, open items).
* Correction by Member 5: Member 3's response note says M5-001 confirmed the reproduction "on Windows". It did not: M5-001 and M5-002 ran on Linux. On Windows only the DTM stage was run (Member 4); stage 1 has not been run on Windows by anyone.

### M5-001: verification of Member 3 and Member 4 outputs (no PDAL run)
* Run ID: M5-001
* Date/time and timezone: 2026-12-03, UTC
* Operator: Member 5 with AI assistance (Claude); the group must repeat this check on its own machine (07_scripts/run_all.py)
* Operating system: Linux (assistant sandbox)
* Input files: Member 3 package (03_processed/*.laz, 04_dtm/*.tif, 05_logs/*) and Member 4 package (dtm_04/*.tif)
* Commands: Python (laspy, rasterio, GDAL) reading the files; `sha256` of the four DTMs of Member 3 and of Member 4
* Result: point counts of the four LAZ files agree with results_member3.csv (A: 1,981,789 / 805,771; B: 1,934,040 / 805,221);
  the four DTMs of Member 4 (Windows re-run) are byte-identical to those of Member 3 (Linux): SHA-256 f801228053b6f9b3..., 3987e8e23d94900c...,
  71bf9dd465d53e1b..., 1a4afccc8f7c29bd... (full values in 05_logs/hashes_run4.txt)
* Notes: Member 4's note says "hashes were not compared with member 3's"; they are identical.

### M5-002: independent re-run of Pipelines A and B (stage 1 and DTM stages)
* Run ID: M5-002
* Date/time and timezone: 2026-12-03, UTC
* Operator: Member 5 with AI assistance (Claude)
* Operating system: Linux (assistant sandbox, 1 core); PDAL 2.10.2 (git-version 11cc07, conda-forge); GDAL 3.13.3
* Input file: reconstructed cropped file (the 1,981,789 points of 03_processed/pipeline_A_classified.laz with Classification set to 0;
  the provider classes are not available outside Member 3's package and are reset by the pipelines anyway). This is NOT the file Member 3 used
  (SHA-256 differs) and NOT the raw tile.
* Command: `pdal pipeline 02_pipelines/pipeline_{A,B}.json --readers.las.filename=<input> --filters.crop.bounds="([2533250,2533550],[1152400,1152700])"`,
  then the four `pipeline_{A,B}_dtm_{50cm,1m}.json`; also the same through `07_scripts/run_all.py --runs 2`
* Result: all 8 outputs (4 LAZ, 4 GeoTIFF) have the same SHA-256 as the reference list 05_logs/hashes_run4.txt
* Runtime (single runs, not a group-machine measurement): Pipeline A stage 1 3.4 s and 5.0 s; Pipeline B stage 1 18.6 s and 22.9 s (varies with machine load)
* Notes: not yet tested on the real raw tile (not available to Member 5).

### M5-003: single-JSON pipelines (`pipeline_{A,B}_full.json`)
* Run ID: M5-003
* Date/time and timezone: 2026-12-03, UTC; operator and system as M5-002
* Command: `pdal pipeline 02_pipelines/pipeline_A_full.json --readers.las.filename=<input>` (and B); outputs are named `pipeline_X_full_*` so that the official files are not overwritten
* Result: classified and ground LAZ byte-identical to the reference. DTMs: with `writers.gdal` left to choose its own grid, the grid origin
  moves (x by 0.75 m at 1 m resolution), so cell values differ (up to 5.2 m at building edges). With the grid fixed to the reference grid
  (origin_x, origin_y, width, height) the grid and the valid cells are identical but values still differ by up to 0.055 / 0.107 m (A 1 m / 0.5 m)
  and 0.049 / 0.073 m (B 1 m / 0.5 m). A plain `readers.las -> writers.gdal` with that fixed grid also differs (0.055 m), so the cause is
  the explicit grid options, not the chaining. The official DTMs therefore stay those of Members 3 and 4.

### M5-004: IDW parameter sweep
* Run ID: M5-004
* Date/time and timezone: 2026-12-03, UTC; operator and system as M5-002
* Command: `python 07_scripts/idw_sweep.py` (30 DTMs of Pipeline A ground points; radius 0.5-3.0 m, window_size 0/3/6, resolutions 1 and 0.5 m)
* Output file: 05_logs/param_tests/idw_nodata_sweep.csv (same result in two independent runs)

### M5-005: results table and difference statistics
* Run ID: M5-005
* Date/time and timezone: 2026-12-03, UTC
* Operator: Member 5 with AI assistance (Claude)
* Operating system: Linux (assistant sandbox); PDAL 2.10.2, GDAL 3.13.3
* Command: `python 07_scripts/collect_results.py`, `python 07_scripts/make_figures.py`
* Output files: 05_logs/results_comparison.csv, runtime_by_machine.csv, diff_stats_recomputed.json; 06_figures/fig5_*.png
### M5-006: verification with the real cropped file (Member 2) and Member 3's update
* Run ID: M5-006
* Date/time and timezone: 2026-12-09, UTC
* Operator: Member 5 with AI assistance (Claude)
* Operating system: Linux (assistant sandbox); PDAL 2.10.2 (conda-forge), GDAL 3.13.3
* Input file: swisssurface3d_2533_1152_cropped.laz (uploaded by Member 5), SHA-256 cf639eeb2c0e390d3754e9593eaace99351a6c210eb02cf159fe7c044c4a9f44 (equals the value recorded by Members 2 and 3); it still holds the provider classes
* Commands: `pdal pipeline 02_pipelines/pipeline_{A,B,B_mult22}.json --readers.las.filename=00_raw/input_cropped_by_member2.laz --filters.crop.bounds="([2533250,2533550],[1152400,1152700])"`, then the DTM JSONs of A, B and B_mult22; then `python 07_scripts/verify_f1.py`
* Result: classified and ground LAZ of A and B byte-identical to 05_logs/hashes_run4.txt. Precision/recall/F1/roof leakage of A, B and B_mult22 equal Member 3's values (F1 0.9850 / 0.9848 / 0.9840; leakage 0.037 / 0.043 / 0.098 %). B_mult22: 1,894,668 points after noise removal, 804,595 ground points. DTMs of B_mult22 are on the same grid as A and B; B_mult22 - A: RMSE 0.120 m (1 m) and 0.093 m (0.5 m), 268 and 826 cells with |difference| > 0.5 m; NoData 18.032 % and 25.194 %.
* Share of provider classes removed by the noise filter (multiplier 3.0 / 2.2): class 3 5.8 % / 10.9 %, class 26 15.2 % / 25.9 %, class 2 0.1 % / 0.2 %.
* Note: single-run time of Pipeline A on this machine was about 21 s (loaded machine), against 3.1 s in Member 3's logs: absolute runtime depends strongly on the machine.

### M1-001: environment export (reported by Member 1, not re-run by Member 5)
* Date: 2026-12-10 (upload), operator: Member 1
* Operating system: Windows 11 Version 24H2
* What was done: conda environment `lidar` (conda-forge) exported to `environment.yml`; versions checked in the active environment: Python 3.11.18, PDAL 2.10.2, python-pdal 3.5.5, GDAL 3.13.3, NumPy 2.4.6; QGIS 3.40.15 (own GDAL 3.12.1, PDAL 2.9.0) recorded from the About dialog (see docs/VERSIONS.md)
* Not done yet (Member 1's own status): recreating the environment on a fresh system and running the full pipeline from the raw data

### M5-007: review of environment.yml
* Date: 2026-12-10, operator: Member 5 with AI assistance (Claude)
* Command: `micromamba create -n test --dry-run --platform win-64 -c conda-forge -f environment.yml` (fixed file)
* Result: solved without conflict, 209 packages (Python 3.11.18, PDAL 2.10.2, python-pdal 3.5.5, GDAL 3.13.3, NumPy 2.4.6, matplotlib 3.11.2). Nothing was installed. Changes made to Member 1's export: pip entry `pdal==3.5.5` removed, `matplotlib` added.

### M5-008: run of Pipelines A and B from the raw tile
* Run ID: M5-008
* Date/time and timezone: 2026-12-13, UTC
* Operator: Member 5 with AI assistance (Claude)
* Operating system: Linux (assistant sandbox, 1 core); PDAL 2.10.2 (conda-forge), GDAL 3.13.3
* Input file: the raw tile `00_raw/swisssurface3d_2533_1152_original.laz`, SHA-256 1d7929482b550f909734e58b277462d505c17e7471ad7ed13c578af0cebe9053 (checked by `run_all.py`)
* Command: `python 07_scripts/run_all.py --skip-sweep --runs 2` (Crop is done inside the pipelines, from the raw tile)
* Runtime of stage 1 (Crop to ground LAZ): Pipeline A 15.76 s and 15.90 s; Pipeline B 29.65 s and 30.19 s; DTM steps 0.77 to 1.06 s. Logs: `05_logs/raw_run_M5/`
* Result against the reference of Member 3 (made from the cropped file of Member 2): point counts equal (A 1,981,789 / 805,771; B 1,934,040 / 805,221), classes equal, coordinates equal within 5e-10 m; **hashes differ** because the raw tile has point format 6 and offset (2533000, 1152000, 0) while the cropped file has point format 7 and offset 0; DTMs have the same grid and NoData cells and differ by up to 6.6 mm (1 m) and 5.7 cm (0.5 m).
* Cause tested: points lying exactly on the IDW radius (coordinates are on a 1 cm grid) are included or excluded depending on floating-point rounding. With radius 1.005 m the DTMs from the raw tile and from the cropped file are identical (difference 0); with radius 1.0 m 1,735 cells differ (up to 5.7 cm).
* The two runs from the raw tile gave byte-identical outputs; their hashes are in `05_logs/hashes_from_raw.txt`, which `run_all.py` now uses when the input is the raw tile. The numeric reference for hash mismatches is `05_logs/reference_summary.json`.
* Not done: the same run on Windows (Member 1's reproduction test).

### M5-009: full verification of the repository against the project brief
* Run ID: M5-009
* Date/time and timezone: 2026-12-13, UTC
* Operator: Member 5 with AI assistance (Claude)
* Operating system: Linux (assistant sandbox); PDAL 2.10.2, GDAL 3.13.3, raw tile and cropped file present
* Command: `python 07_scripts/verify_deliverables.py` (from the project root)
* Result: see docs/VERIFICATION_REPORT.md. Every number of the report was recomputed from the files (05_logs/verified_numbers.json). Among others: raw tile hash, size, point count and bounds equal Member 2's records; crop of the raw tile equals Member 2's cropped file point for point; class counts equal; all JSON pipelines validate; all 8 output hashes equal the reference list; precision/recall/F1 equal Member 3's values; the DTM cell values equal an independent IDW computation from the ground points (weight 1/d, median difference 1e-5 m); Member 4's difference rasters equal B minus A.

### M1-002: full Windows reproduction from the raw tile
* Run ID: M1-002
* Date/time and timezone: 2026-12-14, Asia/Tehran; exact time not recorded
* Operator: Member 1
* Git commit: not recorded
* Operating system: Windows 11 Version 24H2, build 26100
* Environment: conda lidar
* Software versions: Python 3.11.18, PDAL 2.10.2, GDAL 3.13.3, NumPy 2.4.6, Matplotlib 3.11.2
* Input file: 00_raw/swisssurface3d_2533_1152_original.laz
* Input SHA-256: 1d7929482b550f909734e58b277462d505c17e7471ad7ed13c578af0cebe9053
* Pipeline JSON: pipeline_A.json, pipeline_B.json and their DTM JSON files
* Command: python 07_scripts/run_all.py --runs 1 --first-run 2
* Parameters: raw tile; crop bounds ([2533250,2533550],[1152400,1152700]); run 02
* Exit status: 0; Workflow completed successfully
* Runtime: run 02 — A 20.876 s; B 55.541 s. Mean across two Windows runs — A 17.625 s; B 44.727 s.
* Raw tile points: 21,041,805 (Initial point count after Crop: 1,981,789)
* Final point count: A classified 1,981,789; A ground 805,771; B classified 1,934,040; B ground 805,221
* Results: all four classified/ground LAZ outputs are byte-identical to reference hashes. DTM hashes differ bytewise, but numerical summary statistics agree with the reference.
* Additional checks: 30 IDW configurations evaluated; result tables and ten figures generated.
* Notes: fresh environment recreation on a separate clean Windows installation remains untested.

* Review by Member 5 (2026-12-15): the four LAZ hashes are identical to `05_logs/hashes_from_raw.txt` (made on Linux), so Windows and Linux give byte-identical LAZ files from the raw tile. The DTM hashes differ from the *earlier* reference only because the DTM JSON files of this run set the grid explicitly (origin_x, origin_y, width, height); with these JSON files a Linux run gives byte-identical DTMs (see M5-010). The first run (run 01) was started with an earlier command; its log is run_A_01.json / run_B_01.json.

### M5-010: independent Linux run of the group's final workflow and comparison with the Windows run
* Run ID: M5-010
* Date/time and timezone: 2026-12-15, UTC
* Operator: Member 5 with AI assistance (Claude)
* Operating system: Linux (assistant sandbox); PDAL 2.10.2, GDAL 3.13.3, Python 3.14
* Input file: raw tile, SHA-256 1d7929482b550f909734e58b277462d505c17e7471ad7ed13c578af0cebe9053
* Command: `python 07_scripts/run_all.py --skip-sweep` with the JSON files and scripts of the final package of 2026-12-14 (only the PDAL path lookup of the scripts was made portable)
* Result: **all 8 outputs (4 LAZ, 4 GeoTIFF) are byte-identical to the files of the Windows run of Member 1**; results_comparison.csv is identical. The 30-row IDW sweep of the Windows run is identical to the Linux sweep. The DTMs of the final run differ from the earlier DTMs (Members 3 and 4, grid derived from the data) in 1,610 to 4,406 cells per DTM (2 to 5 percent), by at most 0.056 m (1 m) and 0.107 m (0.5 m); same grid, same NoData cells; the statistics of the A/B differences agree to 1e-5.
* The reference hash list was updated: `05_logs/hashes_from_raw.txt` (final run) and `05_logs/hashes_from_raw_PREVIOUS_dtm_json_without_explicit_grid.txt`.

