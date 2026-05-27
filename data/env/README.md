# Environment data

Primary-source environment data files read by `cosmo_regulus.env.*` modules.

## Expected files (as the env modules are implemented)

| File | Source | Consumed by |
|---|---|---|
| `change4_lnd_dose_timeseries.csv` | Chang'E-4 LND supplementary data, [Zhang et al. 2020 (*Science Advances*)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7518862/) | `env/change4_lnd.py::load_dose_timeseries` |
| `crater_dose_dataset.csv` | LRO CRaTER public dataset, [Mazur et al. 2011 (*Space Weather*)](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2010SW000641) | `env/crater.py::load_dose_dataset` |
| `hbm3_seu_cross_section.csv` | Vendor or published beam-test cross-section data | `env/seu_rate.py::compute_seu_rate` |

### Auxiliary / working datasets (no loader yet)

| Directory | Source | Status |
|---|---|---|
| `shang2025_lnd_proton_flux/` | Shang et al. 2026, Chang'E-4/LND GCR proton flux + ARTEMIS solar wind, 1-min cadence, 31 lunar cycles (Jan 2019 – Jan 2022), [Dryad `10.5061/dryad.rjdfn2zqb`](https://doi.org/10.5061/dryad.rjdfn2zqb) | Identified, not yet downloaded — see `shang2025_lnd_proton_flux.SOURCE.md`. Intended as a flux-side anchor while the Zhang 2020 dose-rate series is being requested from the LND PI; not a drop-in substitute. |

## What's tracked vs. ignored

- **Primary-source datasets** (the files above) **are committed** to git. They're small (CSV-scale), don't change often, and their immutability is part of what makes the reproductions defensible.
- **Computed caches and derived artifacts** (anything under `data/cache/`, plus `*.npz`, `*.pkl`, `*.parquet` files) are ignored — they're regenerable from the primary sources.

## Adding a new dataset

1. Download the primary source from its DOI / official URL.
2. If it needs preprocessing (e.g., extract from a netCDF or PDF supplement), include the preprocessing notebook under `notebooks/data-prep/` and commit the resulting CSV here.
3. Add a row to the table above with the source citation and the consuming module.
4. Update the relevant module's docstring with the file name it expects.
