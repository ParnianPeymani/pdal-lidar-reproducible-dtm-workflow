# Final parameter table — Pipelines A/B (Member 3)

PDAL 2.10.2. Dataset: swissSURFACE3D tile 2533-1152, crop ([2533250,2533550],[1152400,1152700]); 1,981,789 pts, 22.0 pts/m², spacing 0.21 m; provider ground (class 2) 802,748 pts ≈ 8.9 pts/m². Evidence for every choice: `05_logs/param_tests/*.csv`, `06_figures/smrf_sweep_window_slope.png`, `docs/decisions.md`.

| Stage | Parameter | Value | Justification (evidence) |
|---|---|---|---|
| readers.las | filename | `00_raw/input_cropped_by_member2.laz` (override with `--readers.las.filename`) | Raw tile not available to Member 3; same bounds → same points |
| filters.crop | bounds | `([2533250,2533550],[1152400,1152700])` | From Member 2; result = 1,981,789 pts (identical to Member 2) |
| filters.assign | `Classification[:]=0` | reset | Provider classes (1,2,3,6,9,14,15,17,26,27) must not influence SMRF; kept only as validation reference |
| filters.outlier (B) | method | statistical | No density-dependent radius needed |
| | mean_k | 12 | Flagged % nearly independent of mean_k (8: 2.39 %, 12: 2.41 %, 20: 2.42 % at multiplier 3.0) |
| | multiplier | 3.0 | Provider data are already noise-free. At 2.2: 4.4 % flagged (10.9 % of class-3 vegetation, 0.2 % of ground, ~0 % of buildings). 3.0 is more conservative: 2.4 % |
| | class | 7 | LAS noise class |
| filters.expression (B) | `Classification != 7` | removes flagged points | `filters.outlier` only marks; no `extract` option in PDAL 2.10.2 |
| filters.smrf | cell | 1.0 | ≈5× spacing, ≈22 pts/cell |
| | slope | 0.1 | Best F1 0.9849; leakage of roofs into ground 0.1 % (0.15: 0.96 %, 0.3: ≈11 %) |
| | window | 30 | 30, 60, 120 give identical results; 18 m is too small (leakage up to 12 %). Smallest sufficient value |
| | threshold | 0.3 | Highest F1; swisstopo vertical accuracy ±10 cm (1σ) |
| | scalar | 1.25 | Default; 2.0 gave no gain (F1 0.9844) |
| | returns | default (last, only) | Standard |
| filters.expression | `Classification == 2` | ground | SMRF ground class |
| writers.las | laszip, forward all | | Keeps CRS/scale/offset |
| writers.gdal (stage 2) | resolution | 0.5 m and 1.0 m | ≈2 resp. ≈9 ground pts per cell. **Member 4 decides final values** |
| | output_type / radius / window_size | idw / 1.0 (0.5 m), 1.5 (1 m) / 3 | **Starting values**; NoData 25 % / 17.5 % mostly under buildings |
| | data_type / nodata | float32 / -9999 | |
