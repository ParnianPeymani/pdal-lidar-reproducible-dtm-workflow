# Dataset metadata table (Member 2)

Prepared: 2026-11-16, from 01_info/info_summary.json, info_schema.json,
info_cropped_summary.json, density_full.txt, density_cropped.txt,
class_counts_cropped.json

## Raw file

| Item | Value |
|---|---|
| Raw file | 00_raw/swisssurface3d_2533_1152_original.laz |
| Original download name | swisssurface3d_2025_2533-1152_2056_5728.copc.laz |
| SHA-256 | 1d7929482b550f909734e58b277462d505c17e7471ad7ed13c578af0cebe9053 |
| File size | 135,950,660 bytes |
| Format | LAS 1.4 compressed (COPC), point format 6 |
| Point count | 21,041,805 |
| Horizontal CRS | CH1903+ / LV95, EPSG:2056 |
| Horizontal unit | metre |
| Vertical reference | LN02 (EPSG:5728) per swisstopo; not stored in the file header |
| Vertical unit | metre; not stored in the header. Verified 2026-12-10 by Member 5: EPSG:5728 (LN02 height) has axis unit metre, and the elevations (371.17 to 468.02 m) fit the area |
| Xmin / Xmax | 2533000 / 2533999.99 |
| Ymin / Ymax | 1152000 / 1152999.99 |
| Zmin / Zmax | 371.17 / 468.02 |
| Point density (whole tile) | 21.04 pts/m2 |
| Approx. point spacing | 0.218 m |
| Classified by provider | Yes (Classification dimension present) |
| Dimensions | X, Y, Z, Intensity, ReturnNumber, NumberOfReturns, ScanDirectionFlag, EdgeOfFlightLine, Classification, Synthetic, KeyPoint, Withheld, Overlap, ScanAngleRank, UserData, PointSourceId, GpsTime, ScanChannel |

## Cropped file (input for the pipelines)

| Item | Value |
|---|---|
| Cropped file | 03_processed/swisssurface3d_2533_1152_cropped.laz |
| Crop bounds | ([2533250,2533550],[1152400,1152700]) |
| Crop area | 90,000 m2 (300 m x 300 m) |
| Point count | 1,981,789 |
| Zmin / Zmax | 385.68 / 429.84 |
| Point density (crop) | 22.02 pts/m2 |
| Approx. point spacing | 0.213 m |
| Format | LAZ, point format 7 (not COPC) |

## Class counts in the crop (total 1,981,789)

| Class | Meaning | Points | % |
|---|---|---|---|
| 1 | Unclassified | 40,832 | 2.06 |
| 2 | Ground | 802,748 | 40.51 |
| 3 | Low vegetation | 466,706 | 23.55 |
| 6 | Building | 539,468 | 27.22 |
| 9 | Water | 4,649 | 0.23 |
| 14 | Wire (conductor) | 4 | 0.00 |
| 15 | Transmission tower | 1,084 | 0.05 |
| 17 | Bridge deck | 981 | 0.05 |
| 26 | not yet verified | 124,852 | 6.30 |
| 27 | not yet verified | 465 | 0.02 |

Notes:
- No class 7 or 18 (noise) points in the crop.
- The provider's ground class (2) has 802,748 points; use it as a reference for the SMRF result.
- Classes 26 and 27 are not in the ASPRS table used in the course; meaning not yet verified.