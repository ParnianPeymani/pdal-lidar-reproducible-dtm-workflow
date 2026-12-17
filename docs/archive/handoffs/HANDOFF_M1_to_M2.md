# Handoff to Member 2 — Data Lead

## What Member 1 provides now
- The shared project folder structure.
- `README.md` with project scope, roles and collaboration rules.
- `Raw_Data_Link.txt` as a dataset metadata template.
- `docs/decisions.md`, `docs/VERSIONS.md`, `docs/provenance.md`.
- `.gitignore` and a clearly marked, unverified `environment.yml` template.
- Access to the Git repository, or this ZIP if Git is not yet configured.

## What Member 2 should do first (can start before PDAL is installed)
1. Compare candidate OpenTopography / USGS 3DEP datasets.
2. Select a manageable urban or semi-urban subset with representative ground, buildings and vegetation where possible.
3. Verify dataset citation, license, CRS and horizontal/vertical units.
4. Download the original LAS/LAZ and preserve it unchanged.
5. Complete `Raw_Data_Link.txt`; calculate and record SHA-256.
6. Open the file in QGIS if supported and capture an inspection image.
7. Propose a crop area and record the bounds; final bounds should be agreed with Member 3.

## What depends on PDAL
After Member 1 confirms PDAL is installed and shares the tested environment:
1. Run `pdal info <file> --all` and save as `01_info/info_full.json`.
2. Run `pdal info <file> --summary` and save as `01_info/info_summary.json`.
3. Extract/confirm metadata, schema, dimensions, bounds, point count and CRS.
4. Update the data description and deliver the crop bounds in PDAL syntax:
   `([xmin,xmax],[ymin,ymax])`

## Handoff acceptance checklist
- [ ] Source URL, dataset title, date and license recorded
- [ ] Original file or agreed shared link provided
- [ ] SHA-256 recorded
- [ ] CRS and units verified
- [ ] Full and summary PDAL info JSON files supplied (after PDAL setup)
- [ ] Metadata table supplied
- [ ] QGIS inspection image supplied
- [ ] Crop bounds proposed and explained
- [ ] Dataset description paragraph supplied

Do not fabricate values. Mark unknown values as "not yet verified".
