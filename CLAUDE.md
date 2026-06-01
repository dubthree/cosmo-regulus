# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install (editable, with dev extras)
pip install -e ".[dev]"

# Run all tests
pytest

# Run a single test file
pytest tests/economic/test_pareto.py -v

# Run with coverage
pytest --cov=src --cov-report=term-missing

# Lint and format
ruff check src tests
ruff format src tests

# Run the CLI
cosmo-regulus --version
cosmo-regulus pareto --site connecting-ridge --quality 0.95
```

## Architecture

Three subpackages, one CLI entry point. Build in this order (earlier stages unblock later ones):

### `env/` -- environment model (build first)

Converts measured lunar/orbital dose data into per-GPU SEU rates:

- `change4_lnd.py`: Chang'E-4 LND surface dose anchor (~116 mGy(Si)/yr). Primary anchor for all downstream numbers.
- `crater.py`: LRO CRaTER orbital cross-check. Secondary anchor.
- `shielding.py`: Regolith/Al mass-attenuation of GCR flux.
- `seu_rate.py`: Combines (env, shielding, GPU SKU) into `lambda_SEU` (upsets/GPU/s). Contains the key constants: HBM3 per-bit cross-section (1e-14 cm^2/bit), dose-to-flux conversion factor, SEP burst multiplier (1e4x for 6 h).

### `economic/` -- economic Pareto curve (contribution #1, working in v0)

- `tokens_per_dollar.py`: Hardware + launch + ops amortization model. Key constants: $3k/kg launch, 500 tok/s/GPU for 70B FP8.
- `shielding_mass.py`: Regolith berm deployment cost ($10/m^3 rover-time, largest TBR).
- `pareto.py`: Sweeps (shielding_cm x replicas x scrub_interval) design space. For each cell, evaluates at peak-SEP worst case. Marks Pareto-optimal points among cells meeting quality threshold. Quality model: independent replicas + perfect majority vote (v0 first-cut; see docs/limitations.md for what's excluded).

### `policy/` -- adaptive scheduler (contribution #2, scaffolded, not yet implemented)

- `primitives.py`: Interfaces over detection + recovery primitives.
- `sep_event.py`: Burst-mode detection from particle-flux signal.
- `adaptive.py`: Controller that reads live `lambda_SEU` estimate and dials replica count, scrub interval, detection thresholds in real time.

### `cli.py`

Three subcommands: `pareto` (working), `simulate` and `env validate` (stubbed, return "not yet implemented"). Lazy-imports matplotlib so `--version` is fast.

## Data flow

```
Chang'E-4 LND dose → shielding attenuation → lambda_SEU
                                                   |
                           +-----------------------+---------------------+
                           v                                             v
              policy/adaptive.py                              economic/pareto.py
         (dials primitives in real time)           (sweeps design space, finds frontier)
```

## Key model parameters

Every coefficient that can shift results is in a named constant in the source file where it's used. The most sensitive ones (from `docs/results.md`):

| Constant | Location | v0 value | Status |
|---|---|---|---|
| `LND_SURFACE_DOSE_mGy_per_year` | `env/change4_lnd.py` | 116 | Measured (Zhang 2020) |
| `HBM3_PER_BIT_CROSS_SECTION_cm2` | `env/seu_rate.py` | 1e-14 | Order-of-magnitude estimate |
| `SEP_BURST_MULTIPLIER` | `env/seu_rate.py` | 1e4 | Stand-in piecewise |
| Regolith deployment rate | `economic/shielding_mass.py` | $10/m^3 | **Largest TBR** |
| Launch cost | `economic/tokens_per_dollar.py` | $3k/kg | Starship-cadence planning |

## What's implemented vs. stubbed

- `pareto` subcommand: fully working. Writes `result.png` + `points.csv` to `--output-dir`.
- `env validate` and `simulate` subcommands: return exit code 2 with "not yet implemented."
- `policy/` module: module structure exists, logic not built.

## Test layout

Tests mirror source structure (`tests/economic/`, `tests/env/`, `tests/policy/`). `tests/test_cli.py` exercises the `pareto` subcommand end-to-end including artifact creation and error paths.

## Experiment artifacts

`experiments/01-pareto-baseline/` contains the committed baseline run (`result.png`, `points.csv`). Re-run with `cosmo-regulus pareto --site connecting-ridge --quality 0.95` to regenerate. Do not commit regenerated artifacts unless the model or parameters changed intentionally.
