"""Reproject every project layer in a folder to UTM 31N and save as GeoPackages.

Handles vector files (.gpkg, .shp, .geojson) and CSVs with latitude/longitude.
Run from the root of your repository:
    uv run month-03/week-13/my_batch.py
"""
import logging
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd

INPUT_FOLDER = Path("data/raw/project_layers")
OUTPUT_FOLDER = Path("data/processed/project_layers_utm")
SUMMARY_FILE = Path("month-03/week-13/my_batch_summary.csv")
LOG_FILE = Path("month-03/week-13/my_batch.log")
WORKING_CRS = "EPSG:32631"
SPATIAL_SUFFIXES = {".gpkg", ".shp", ".geojson"}
OVERWRITE = False

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()],
)
logging.getLogger("pyogrio").setLevel(logging.WARNING)


def read_layer(path):
    """Return a GeoDataFrame, or raise ValueError with a clear reason."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        table = pd.read_csv(path, encoding="utf-8-sig")
        missing = {"latitude", "longitude"} - set(table.columns)
        if missing:
            raise ValueError(f"missing columns: {sorted(missing)}")
        return gpd.GeoDataFrame(
            table,
            geometry=gpd.points_from_xy(table["longitude"], table["latitude"]),
            crs="EPSG:4326",
        )
    layer = gpd.read_file(path)
    if layer.crs is None:
        raise ValueError("layer has no CRS, so it cannot be reprojected safely")
    return layer


def process_one(path):
    out_path = OUTPUT_FOLDER / f"{path.stem}_utm31.gpkg"
    if out_path.exists() and not OVERWRITE:
        logging.info("Skipping %s, output already exists", path.name)
        return {"file": path.name, "status": "skipped",
                "features": None, "input_crs": None}
    layer = read_layer(path)
    input_crs = str(layer.crs)
    layer = layer.to_crs(WORKING_CRS)
    layer.to_file(out_path, layer=path.stem)
    logging.info("Reprojected %s: %d features, %s to %s",
                 path.name, len(layer), input_crs, WORKING_CRS)
    return {"file": path.name, "status": "done",
            "features": len(layer), "input_crs": input_crs}


def main():
    start = time.perf_counter()
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    results = []
    for path in sorted(INPUT_FOLDER.glob("*")):
        if path.suffix.lower() not in SPATIAL_SUFFIXES | {".csv"}:
            logging.info("Ignoring %s (not a supported layer type)", path.name)
            continue
        try:
            results.append(process_one(path))
        except Exception as error:
            logging.error("Failed on %s: %s", path.name, error)
            results.append({"file": path.name, "status": "failed",
                            "features": None, "input_crs": None})
    summary = pd.DataFrame(results)
    summary["features"] = summary["features"].astype("Int64")
    summary.to_csv(SUMMARY_FILE, index=False)
    elapsed = time.perf_counter() - start
    logging.info("Finished %d files in %.1f seconds", len(results), elapsed)
    print(summary)


if __name__ == "__main__":
    main()