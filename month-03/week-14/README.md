# Month 3: Geospatial Python and automation

## The question

Which wards in Ife Central are furthest from a health facility, and how many people live in the parts that are more than 2 km from one?

## What the pipeline does

`month-03/week-14/pipeline.py` runs five stages in order, using the functions in `ward_tools.py`:

1. **load()** reads the ward layer and the facility layer, and builds the ward population table by summing the population raster inside each ward. It stops with a clear message if a vector input is empty or has no CRS.
2. **prepare()** puts both vector layers in EPSG:32631 (WGS 84 / UTM zone 31N) and repairs invalid geometry, so every area is in square metres and every distance in metres.
3. **analyse()** adds one indicator per ward:
   - `area_km2`: ward area
   - `facilities`: number of facilities inside the ward (spatial join)
   - `nearest_km`: distance from the ward centre to the nearest facility
   - `pct_beyond_2km`: share of the ward's area more than 2 km from any facility
   - `mean_elev_m`: mean elevation from the SRTM DEM (zonal mean)
   - `mean_ndvi`: mean NDVI from Landsat 8 (zonal mean)
   - `pop_beyond_2km`: number of people living more than 2 km from any facility, summed from the population raster (a function I wrote for this project)
   - `population`: ward population, joined from a table by ward name
4. **check()** tests the results and logs a warning when something looks wrong: every facility counted in exactly one ward, every percentage between 0 and 100, and people beyond 2 km never more than the ward's population. `analyse()` also warns if the population table does not match every ward.
5. **export()** writes the GeoPackage, the CSV, the map and the log.

## How to run it

1. Clone the repository and run `uv sync` to install the environment.
2. Put the input files in place (see `data-notes.md` for sources). Two inputs are prepared once by a script, in the same way as downloading a file:
   - `uv run month-03/week-12/my_index.py` makes `data/processed/ndvi_20250110.tif`
   - `uv run month-03/week-14/clip_population.py` clips the Nigeria population raster to the wards and saves `data/raw/population_wards.tif`
3. From the repository root: `uv run month-03/week-14/pipeline.py`. This is the only command needed to produce every output.

To test that it is reproducible, delete `month-03/week-14/outputs` and run step 3 again. The same four files come back.

## Inputs

| File | Source | Notes |
|---|---|---|
| `data/processed/ife_central_wards.gpkg` | GRID3 Operational Wards v4 | 11 wards, downloaded 8 Nov 2026, name column `ward` |
| `data/processed/my_facilities.gpkg` | GRID3 health facilities | 48 points |
| `data/raw/population_wards.tif` | GRID3 Nigeria population v3.0 gridded, clipped by `clip_population.py` | EPSG:4326, not resampled, not committed. The pipeline sums it per ward to make the population table, and uses it again for `pop_beyond_2km` |
| `data/raw/srtm_ife.tif` | SRTM 1 Arc-Second Global, tile N07E004, USGS EarthExplorer | EPSG:4326, about 30 m, not committed |
| `data/processed/ndvi_20250110.tif` | Landsat 8 scene LC08_L2SP_190055_20250110, land cloud cover 0.22% | NDVI computed in Week 12, not committed |

## Outputs

All outputs are written to `month-03/week-14/outputs/`.

| File | What it holds |
|---|---|
| `ward_indicators.gpkg` | The 11 wards with all indicator columns, for use in GIS |
| `ward_indicators.csv` | The same table without geometry, for spreadsheets |
| `Health facility reach by ward, Ife Central.png` | Map of the share of each ward beyond 2 km, with the facilities |
| `pipeline.log` | Log of the latest run, including any warnings |

## Findings

Only two of the 11 wards have any area more than 2 km from a facility. Iremo I has 42.1% of its area beyond 2 km, which is 21,039 of its 67,748 people (31.1%), and Mooreojaja has 12.0% of its area beyond 2 km, which is 79 of its 39,165 people. The other nine wards are fully within 2 km. Across the 11 wards, 21,118 of 208,404 people (10.1%) live beyond 2 km of a facility. The share of area overstates the share of people in Iremo I (42.1% of area against 31.1% of people), because the population is concentrated closer to the facilities. Of the 48 facilities, 43 fall inside the wards (15 in Mooreojaja), and the pipeline logs a warning that the other 5 lie outside every ward.

## Limitations

- **The ward layer and the LGA boundary disagree.** The wards cover 83.5 km2 and the boundary 143.2 km2, and they overlap by only about 71 km2. The northern part of the old boundary has no wards, so every number above describes the ward layer only, and the share of people beyond 2 km is probably too low for the whole LGA. Which layer is correct is not confirmed. It also means I cannot compare these results with my Month 1 figure (6.83% of the population beyond 2 km), which used the boundary.
- **A 2 km straight-line buffer ignores roads and rivers.** Real travel distances are longer, so the people beyond 2 km on foot or by road are more than the indicator shows.
- **`nearest_km` is measured from the ward centre.** For a large ward this hides the far edges: Iremo I's centre is 1.11 km from a facility although 42.1% of its area is beyond 2 km.
- **The 5 facilities outside every ward are not counted in any ward's total**, but they are still used when building the 2 km reach.
- **Population is a modelled gridded estimate, not a census.** Cells are assigned to a ward by their centre, so cells on a ward edge can fall on either side.
- **All facilities count equally.** The indicators do not account for facility type, capacity or opening hours.
- **NDVI and elevation are single-date, single-source context columns** (a dry-season Landsat scene from 10 January 2025) and play no part in the accessibility result.

## Weekly work

- [Week 10](week-10/) GeoPandas
- [Week 11](week-11/) CRS and spatial operations
- [Week 12](week-12/) Rasters
- [Week 13](week-13/) Batch processing
- [Week 14](week-14/) Pipeline