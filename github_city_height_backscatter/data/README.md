# Data inventory and required inputs

The raw/source inputs are not included in this repository. They may be large and may carry third-party redistribution restrictions. The analysis script expects four files in `data/input/` (or paths passed on the command line):

| Filename | Required content | Important columns |
|---|---|---|
| `validated_city_grid.csv` | Grid-level validated city data | `city`, `longitude`, `latitude`, `height_area_weighted_mean_m`, `ASCAT2020_summer_mean_pr`, `n_buildings`, `footprint_area_sum_m2`, `building_coverage` |
| `municipalities_grid.csv` | Four-municipality grid data | `city`, `grid_lon`, `grid_lat`, `height_area_weighted_mean_m`, `ASCAT2020_summer_mean_pr`, `n_buildings`, `footprint_area_sum_m2`, `building_coverage` |
| `gansu_shaanxi_grid.csv` | Gansu/Shaanxi grid data | `city` (Chinese city name), `grid_lon`, `grid_lat`, `height_area_weighted_mean_m`, `ASCAT2020_summer_mean_pr`, `n_buildings`, `footprint_area_sum_m2`, `core_building_coverage` |
| `county_boundaries.shp` | County polygons in a readable CRS, with sidecars | `gb` administrative code field |

The three tables combine building morphology/height and backscatter variables. Their original sources include 3D-GloBFP and CBMF-derived products, plus ASCAT backscatter; source versions and licences must be recorded by the data provider before public release. The county-boundary layer also needs its source and redistribution terms documented. Do not infer a licence from public accessibility.

The checked-in tables are city-level model summaries, not the raw input data. The script can produce row-level grid audit and plot-source tables, but these stay under the ignored `results/generated/` directory by default. If publication requires sharing them, first clear redistribution rights and add full provenance, version/date, units, coordinate reference, missing-data and licence metadata.
