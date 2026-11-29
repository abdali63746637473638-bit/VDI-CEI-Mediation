# Building height and ASCAT backscatter across 25 Chinese cities

This repository contains the analysis code and selected outputs for the 25-city comparison of building height and ASCAT backscatter. The current analysis uses 2020 summer ASCAT PR values on native 0.05° grid cells (roughly 5 km; not equal-area projected 5 km cells).

## What is here

- `src/run_all_city_analysis.py`: rebuilds the city grid audit, regressions, fitted figures and source tables from user-supplied inputs.
- `results/tables/`: city-level regression results and pooled/sensitivity results from the 18 November 2026 run.
- `results/figures/`: pooled fit, three-page 3 × 3 city panels (page 3 includes Chongqing), per-city plots, and print/vector versions.
- `data/input/`: intentionally empty. Put authorized input files here; see `data/README.md`.

## Cities in the final 25-city sample

Beijing, Changchun, Changsha, Chengdu, Chongqing, Guangzhou, Harbin, Hefei, Kunming, Nanchang, Nanjing, Nanning, Nantong, Shanghai, Shenyang, Shenzhen, Suzhou, Taiyuan, Tianjin, Wuhan, Xiamen, Xi'an, Xuzhou, Zhengzhou and Zhenjiang.

The selected sample excludes Foshan, Zhuhai, Dongguan, Fuzhou, Lanzhou, Guiyang and Dalian. The working source inventory contained a small legacy Suzhou batch whose three cells were all reassigned by the administrative-majority rule; those cells do not contribute to the final Suzhou fit. Use `city_regression_summary.csv` for the final city sample sizes.

## Main model

The pooled model is `PR ~ height + building coverage + city fixed effects`. Its height coefficient is the conditional association after controlling for coverage and city. City-specific fits are separate models, `PR ~ height + building coverage`; a separate city fixed effect cannot be estimated within a single city. City-specific p-values are adjusted across the 25 cities using Benjamini–Hochberg (BH). Figures show pointwise 95% HC3 confidence intervals for the fitted mean, not prediction intervals.

The 18 November 2026 pooled result was β = 0.00510 m⁻¹ (HC3 95% CI 0.00379–0.00642; p = 2.91 × 10⁻¹⁴; R² = 0.674; n = 1,360 grid cells across 25 cities). This is a cross-sectional conditional association, not evidence of causation and not, by itself, a validation of the 2007–2023 time-series retrieval.

## Run it

1. Install Python 3.12 and the tested package versions listed in `requirements.txt`.
2. Place three permitted input tables and the county-boundary dataset in `data/input/` using these filenames:
   - `validated_city_grid.csv`
   - `municipalities_grid.csv`
   - `gansu_shaanxi_grid.csv`
   - `county_boundaries.shp` (include its matching `.dbf`, `.shx` and `.prj` sidecars)
3. Run from this repository folder:

   ```powershell
   python src/run_all_city_analysis.py
   ```

   Or provide paths explicitly with `--validated-grid-csv`, `--municipalities-grid-csv`, `--gansu-shaanxi-grid-csv`, `--admin-boundaries` and `--output-dir`.

The script writes complete cell-level audit/source tables to `results/generated/`. That directory is git-ignored because its files contain spatially indexed, third-party-derived grid values. Review the source-data terms before sharing those files publicly.

## Important interpretation limits

- The response is 2020 summer ASCAT PR; the model is cross-sectional.
- Source footprints/heights and city-core definitions are mixed across batches, as described in the accompanying run records.
- The grid is native 0.05° and varies in ground area with latitude.
- The area-majority administrative rule changes some cell labels; it does not re-extract buildings.
- HC3 uncertainty does not itself correct spatial autocorrelation.
- A strong association with height does not establish that backscatter measures long-term vertical development intensity. Temporal validation, sensitivity analyses and consistent source definitions are still needed.

## Sharing and licensing

Do not upload source or derived grid-level datasets until the applicable terms for ASCAT, 3D-GloBFP, CBMF and the county boundaries have been checked. GitHub visibility does not grant redistribution rights. No code or data licence is assigned yet; see `LICENSE_STATUS.md`.
