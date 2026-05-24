# Results

**First-cut model.** Numbers below are produced by the v0 economic Pareto pipeline at commit time and should be read as engineering planning estimates, not flight-grade predictions. Every model coefficient is annotated with its source (or flagged as a first-cut assumption) in the source files; see [`docs/limitations.md`](limitations.md) for the full list of caveats.

## 1. Economic Pareto curve -- lunar-polar GPU compute

Headline chart from `cosmo-regulus pareto --site connecting-ridge --quality 0.95`:

![Economic Pareto curve](../experiments/01-pareto-baseline/result.png)

**Setup:** 1000 H100-class GPUs at a Connecting Ridge polar site, 200 m^2 footprint, regolith berm shielding. SEU rates are computed at *peak SEP-event flux* (10^4x background, derived from the v0 piecewise SEP model) so that any configuration meeting the quality bar also survives the worst design point. Underlying environment anchor: Zhang et al. 2020 Chang'E-4 LND surface dose of ~116 mGy(Si)/yr.

### Pareto-optimal points at quality >= 0.95

| shielding (cm regolith) | replicas | scrub interval (h) | quality | shielding cost (USD) | \$/M-tokens |
|---:|---:|---:|---:|---:|---:|
| 100 | 1 | 168 | 0.9627 | 2,000 | **0.15** |
| 50 | 2 | 168 | 0.9755 | 1,000 | 0.30 |
| 25 | 3 | 168 | 0.9723 | 500 | 0.46 |

(Underlying data: [`experiments/01-pareto-baseline/points.csv`](../experiments/01-pareto-baseline/points.csv), 84 evaluated points total.)

### What the v0 frontier says

- **Shielding wins big at the low end.** Adding 100 cm of regolith berm (a one-time \$2k rover-time line) collapses the per-token cost to \$0.15/M -- cheaper than buying a second replica forever.
- **Replicas are expensive at scale.** A 3-replica configuration costs ~3x the per-token rate of a single-replica configuration at the same effective throughput, because each replica is a full GPU footprint we pay capex + launch for.
- **Scrub interval barely moves quality in v0.** The first-cut quality model treats per-token flip probability as scrub-interval-independent (see the v0 quality model note below), so all Pareto winners use the longest scrub interval (168 h) to minimize throughput overhead. A v1 model with residual-error accumulation between scrubs will shift this; expect Pareto winners to migrate to shorter scrub intervals.
- **The headline:** at the design quality bar of 0.95, the cheapest survivable configuration is **100 cm regolith + 1 replica + weekly scrub at \$0.15/M-tokens**. The "comfortable middle" -- 50 cm + 2 replicas at \$0.30/M-tokens -- buys a meaningful quality margin (0.9755 vs 0.9627) for 2x the per-token cost.

## 2. First-pass assumptions flagged for review

These are the coefficients the v0 number is most sensitive to. Each should be re-grounded before any number leaves the planning phase.

| Coefficient | v0 value | Source / status | Where it lives |
|---|---|---|---|
| GCR mass-attenuation through regolith/Al | mu = 0.02 cm^2/g | First-cut, OLTARIS / HZETRN trend | `env/shielding.py` |
| Dose-rate -> particle-flux conversion | 0.04 (cm^2/s)^-1 per (mGy/yr) | Derived from Mewaldt 2010 Bartol GCR, mid-range | `env/seu_rate.py` |
| HBM3 per-bit cross-section | 1e-14 cm^2/bit | Order of magnitude from Suncatcher 2025 beam-test | `env/seu_rate.py` |
| SEP event multiplier | 1e4 for 6 h at t=12 h | Stand-in piecewise function | `env/seu_rate.py` |
| Regolith deployment rate | \$10/m^3 rover-time | Planning placeholder, **largest TBR** | `economic/shielding_mass.py` |
| Launch cost | \$3,000/kg | Starship-cadence planning | `economic/tokens_per_dollar.py` |
| Tokens/s per H100 (70B dense) | 500 | Single-stream FP8 baseline | `economic/tokens_per_dollar.py` |
| Quality model | independent replicas, perfect vote | First-cut, no common-mode correlation | `economic/pareto.py` |
| Scrub overhead | 60 s downtime per scrub | First-cut | `economic/pareto.py` |

## 3. v0 quality model -- what's in, what's out

**In:** per-replica per-token flip probability from peak-SEP lambda_SEU; majority-vote of independent replicas.

**Out:**
- Bit-position correlation across replicas (SEP events are spatially correlated; treating replicas as independent is optimistic).
- Imperfect voting (silent corruption when 2-of-3 replicas agree on a wrong answer).
- Residual error accumulation between scrubs (the first-order model has scrub interval cancel out; v1 with TID drift will not).
- Compute-unit transient faults (Tensor Cores), register-file upsets, instruction cache faults.

All of these will shift the v0 Pareto frontier. The expected direction: higher cost at the same quality bar, with the Pareto winners migrating to *more* shielding and *more frequent* scrubs as more failure modes are added.

## How to reproduce

```bash
.venv/bin/cosmo-regulus pareto --site connecting-ridge --quality 0.95
```

This regenerates `experiments/01-pareto-baseline/result.png` and `points.csv`. Tests covering the underlying model live in `tests/economic/` and `tests/env/`; run with `.venv/bin/pytest -v`.
