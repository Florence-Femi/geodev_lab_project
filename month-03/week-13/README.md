# Week 13: Batch processing and automation

All scripts are in `month-03/week-13/` and are run from the repository root with `uv run`.

## What this folder contains

| File | What it does |
|---|---|
| `paths_demo.py` | Guided practical: finds the CSV files in a folder with pathlib and prints each name, stem and suffix. |
| `batch_convert.py` | Guided practical: converts every facility CSV in `data/raw/lga_facilities` to a GeoPackage of points, with logging and per-file error handling. |
| `my_batch.py` | My own challenge: reprojects every project layer in a folder to EPSG:32631, with logging and per-file error handling. |
| `batch_summary.csv`, `batch_run.log` | Summary and log from the guided script. |
| `my_batch_summary.csv`, `my_batch.log` | Summary and log from my own script. |

## Guided practical

`batch_convert.py` processed six LGA files (Akinyele, Egbeda, Ibadan North, Ibadan North East, Ibadan South West and Ido). On the first run five converted and `egbeda.csv` failed with a clear message, `missing columns: ['latitude', 'longitude']`, and the batch carried on. On the second run the five good files were skipped because their outputs already existed, and the log kept the history of both runs.

Egbeda uses `lat`, `lon` and `facility` where the other files use `latitude`, `longitude` and `name`. I fixed this in code with a rename step inside `csv_to_points`, so the raw file stays exactly as it was supplied. Egbeda then converted (15 points) and the other five were skipped.

## My own script: `my_batch.py`

**Task.** Reproject every layer in a folder to EPSG:32631 (WGS 84 / UTM zone 31N) and save each one as a GeoPackage. I chose this because new project layers will keep arriving during the health facility accessibility project, and the script records each file's original CRS, so it doubles as a CRS check.

**Input folder:** `data/raw/project_layers/`, which holds copies of my Ife Central layers. The raw originals are never changed.

| Layer | Features | Input CRS | Result |
|---|---|---|---|
| `my_facilities.gpkg` | 48 | EPSG:32631 | done |
| `ife_central_wards.gpkg` | 11 | EPSG:4326 | reprojected to EPSG:32631 |
| `ife_central_boundary_utm31.gpkg` | 1 | EPSG:32631 | done |
| `roads_ife_central_utm31.gpkg` | 3,157 | EPSG:32631 | done |
| `facilities_bad_headers.csv` | n/a | n/a | failed on purpose |

**Output folder:** `data/processed/project_layers_utm/`.

**How it is built.** A docstring explains how to run it, and the settings are in capitals at the top. It has two functions of its own: `read_layer`, which loads a CSV or a vector file and raises a `ValueError` with a clear reason if the coordinate columns are missing or the layer has no CRS, and `process_one`, which handles one file and returns a dictionary for the summary. A loop over `sorted(glob(...))` wraps each file in `try` and `except`, so one bad file is logged and the rest still run.

## What broke and what the log said

I added `facilities_bad_headers.csv`, a test file with `lat` and `lon` headings, to simulate facility data arriving in a different format from another team. The log recorded:

```
ERROR Failed on facilities_bad_headers.csv: missing columns: ['latitude', 'longitude']
```

The other files were still processed. The summary marks the file as `failed`.

**A mistake in my first run.** The input folder at first held `health_facilities.csv`, which has 41 points and is the Classroom starter file, not my own 48 facilities. The log shows it converting with 41 features. I noticed the count, swapped in my own `my_facilities.gpkg`, deleted the starter file's output, and ran again. The second run shows `my_facilities.gpkg` with 48 features, the existing outputs skipped, and the bad file failed. The summary CSV only describes the latest run, so the first run is in `my_batch.log`.

## Design decisions

- **Raw files are never edited.** The script writes new GeoPackages to `data/processed/`.
- **Rasters are never reprojected.** Reprojecting a raster means resampling it, which changes its pixel values, so my population raster stays on its original grid. The script only handles vector files and CSVs, and it ignores other file types.
- **Existing outputs are skipped** unless `OVERWRITE` is set to `True`, so a rerun is quick and safe.

## Limitations

- The log says "Reprojected" even when a layer was already in EPSG:32631, because the script does not check for that. It changes nothing in those cases, but the wording is misleading.
- CSV coordinates are assumed to be longitude and latitude in EPSG:4326. A CSV holding UTM coordinates in those columns would be placed wrongly without an error, so an unfamiliar CSV needs a quick look first.
- Only the first layer of a multi-layer GeoPackage is read.
- Skipped files are not reprocessed if the input changes, unless `OVERWRITE` is turned on.
- `batch_summary.csv` and `my_batch_summary.csv` describe only the latest run, while the log holds the full history.