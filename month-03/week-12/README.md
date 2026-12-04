# Week 12: Raster inspection, NDVI and zonal statistics

Study area: Ife Central, Osun State. All scripts are in `month-03/week-12/` and are run from the repository root with `uv run`.

## Data

| Dataset | Details |
|---|---|
| DEM | SRTM 1 Arc-Second Global, tile N07E004, GeoTIFF, from USGS EarthExplorer (downloaded 23 Nov 2026). Saved as `data/raw/srtm_ife.tif` so it does not overwrite the teaching `dem.tif`. |
| Landsat | Landsat 8 OLI/TIRS Collection 2 Level-2 surface reflectance, scene `LC08_L2SP_190055_20250110_20250122_02_T1` (path 190, row 055), acquired 10 Jan 2025, land cloud cover 0.22%. Bands used: `SR_B4` (red) and `SR_B5` (near-infrared). |
| Zones | Ward layer `data/processed/my_ward_counts.gpkg` (GRID3 Operational Wards v4, 11 wards), with the ward name in the `ward` column. |

The scene is from the dry (harmattan) season, so vegetation is drier and NDVI is lower than it would be in the rainy season. The raster files are not uploaded to GitHub, because `.gitignore` excludes `.tif` files.

## Scripts and outputs

| File | What it does |
|---|---|
| `my_inspect.py` | Prints the inspection checklist for the SRTM DEM and checks width x resolution against the bounds. |
| `my_index.py` | Computes NDVI from the Landsat red and near-infrared bands and saves `data/processed/ndvi_20250110.tif`. |
| `my_zonal.py` | Calculates mean NDVI per ward and saves `zonal_ndvi.csv`. |
| `my_map.py` | Plots NDVI with a colour bar and the ward boundaries, saved as `my_map.png`. |

## 1. Inspection of the DEM (`my_inspect.py`)

- Size: 3601 x 3601 pixels, 1 band, data type `int16` (elevation in metres).
- CRS: EPSG:4326, so the pixel size is in degrees: 0.000278 degrees (1 arc-second, about 30 m).
- Bounds: 4.0 to 5.0 degrees E and 7.0 to 8.0 degrees N, which contains Ife Central.
- Nodata value: -32767. This must be masked before computing statistics.
- Resolution check: width x pixel size (1.00028 degrees) equals right minus left (1.00028 degrees), and the height check also matches, so the raster is internally consistent. The extent is slightly over one degree because 3601 pixels span the tile with an extra pixel at the edge, which is normal for SRTM.
- Because the pixel size is in degrees, I would reproject the DEM to UTM (EPSG:32631) before measuring distance, slope or area.

## 2. NDVI (`my_index.py`)

NDVI = (NIR - Red) / (NIR + Red), using the Landsat Collection 2 scale factor (value x 0.0000275 - 0.2) to convert to surface reflectance.

**Problem found and fixed.** My first run gave a maximum NDVI of 25.95, which is impossible because NDVI must lie between -1 and 1. The scale factor makes raw values below about 7273 negative, and in shadow, water edges and scene borders this made `NIR + Red` almost zero, so the division blew up. I had only masked raw zeros. I fixed it by keeping only pixels where both bands have reflectance between 0 and 1 before dividing.

**Result after the fix (whole scene):** minimum -0.12, maximum 0.9999, mean 0.535. All values are now within -1 to 1.

## 3. Zonal statistics (`my_zonal.py`)

The wards were reprojected to the raster CRS (EPSG:32631), then for each ward the NDVI raster was clipped to the ward polygon and the valid pixels were averaged.

| Ward | Mean NDVI | Valid pixels |
|---|---|---|
| Iremo III | 0.182 | 461 |
| Ilare III | 0.194 | 269 |
| Ilare IV | 0.196 | 509 |
| Iremo IV | 0.205 | 103 |
| Iremo V | 0.227 | 846 |
| Ilare II | 0.270 | 1,021 |
| Akarabata | 0.279 | 2,796 |
| Ilare I | 0.309 | 4,125 |
| Iremo II | 0.323 | 4,741 |
| Mooreojaja | 0.387 | 16,231 |
| Iremo I | 0.444 | 61,706 |

**Sanity check.** Each pixel is 30 m x 30 m (0.0009 km2). Iremo I has 61,706 pixels, about 55.5 km2, and Mooreojaja has 16,231 pixels, about 14.6 km2. Both agree with the ward areas from Week 11, so the clipping is reading the right areas.

## 4. Map (`my_map.png`)

NDVI is shown with a red-yellow-green colour scale (0 to 0.9) and the ward boundaries drawn on top. The northern and eastern wards (Iremo I, Mooreojaja) are the greenest, and the small wards in the south-east are the reddest. A dark red patch next to Iremo II is the OAU dam. Water absorbs near-infrared, so its NDVI is near zero.

## What the results suggest

- Mean NDVI ranges from 0.18 (Iremo III) to 0.44 (Iremo I) across the wards.
- The small, compact wards in the south-east (Iremo III, IV, V and Ilare II, III, IV) have the lowest NDVI. This suggests more built-up land, since built surfaces reflect little near-infrared.
- The two largest wards (Iremo I and Mooreojaja) have the highest NDVI, which suggests more farmland and vegetation.
- This is an interpretation from NDVI alone. I have not checked it against a land cover map.

## Limitations

- The wards cover only about 83 km2 of the 143 km2 LGA (see the layer disagreement noted in Week 11), so these results describe the ward layer, not the whole LGA.
- Small wards rest on few pixels (for example Iremo IV has 103), so their means are less reliable than those of the large wards.
- The OAU dam beside Iremo II has near-zero NDVI. It lowers Iremo II's mean, so that value reflects land and water together.
- Only one date was used, so there is no seasonal comparison, and the dry-season scene lowers NDVI everywhere.
- The overall mean of 0.535 is for the whole Landsat scene, not for the wards.
- I used NDVI only for the zonal statistics. The DEM was inspected but not used in the zonal step.