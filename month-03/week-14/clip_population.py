"""Clip the Nigeria population raster to the Ife Central wards plus a margin.

Run from the root of your repository:
    uv run month-03/week-14/clip_population.py
"""
from pathlib import Path

import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds

NIGERIA_TIF = Path("data/raw/NGA_population_v3_0_gridded/NGA_population_v3_0_gridded.tif")
WARDS = Path("data/processed/ife_central_wards.gpkg")
OUT_TIF = Path("data/raw/population_wards.tif")
MARGIN_DEG = 0.02

wards = gpd.read_file(WARDS)
with rasterio.open(NIGERIA_TIF) as src:
    minx, miny, maxx, maxy = wards.to_crs(src.crs).total_bounds
    window = from_bounds(
        minx - MARGIN_DEG, miny - MARGIN_DEG,
        maxx + MARGIN_DEG, maxy + MARGIN_DEG,
        src.transform,
    )
    window = window.round_offsets().round_lengths()
    data = src.read(1, window=window)
    profile = src.profile
    profile.update(
        height=data.shape[0],
        width=data.shape[1],
        transform=src.window_transform(window),
        tiled=False,
    )
    profile.pop("blockxsize", None)
    profile.pop("blockysize", None)
    print("CRS:", src.crs, "| nodata:", src.nodata, "| clipped shape:", data.shape)

with rasterio.open(OUT_TIF, "w", **profile) as dst:
    dst.write(data, 1)
print("Saved", OUT_TIF)