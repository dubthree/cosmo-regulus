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

## 4. Single-event latch-up (SEL) -- the destructive axis

The Pareto curve above is a *soft-error* story. Single-event latch-up (SEL) is a separate, potentially destructive failure mode: a heavy ion above the device threshold LET triggers a parasitic latch-up that permanently destroys an unscreened commercial part. It is modeled in `env/sel_rate.py` (physics) and `economic/sel_economics.py` (attrition economics), surfaced via `cosmo-regulus sel`.

**Why it is a distinct axis.** SEL is NOT mitigated by ECC, scrubbing, or replicas, and a regolith berm barely attenuates the high-LET heavy ions that cause it. So it does not appear anywhere on the SEU Pareto frontier; it shows up as permanent hardware attrition (replacement CapEx + relaunch), a downtime line, and a hard availability floor.

**Model.** Per-device SEL rate is the integrated heavy-ion flux above the device threshold LET (a power-law roll-off in the LET cut, weakly shielding-dependent and floored above zero for the penetrating high-LET tail) convolved with a saturating Weibull SEL cross-section. The destructive fraction is `1 - latchup_survivability`. The fleet replacement count, availability, and an additive $/M-tokens line follow.

### v0 SEL readout (quiet GCR, 1000 H100-class GPUs, 100 cm regolith, unmitigated)

`cosmo-regulus sel --site connecting-ridge --shielding-cm 100`:

| quantity | value |
|---|---:|
| SEL events / device / yr | 0.4511 |
| destructive / device / yr | 0.4511 |
| fleet replacements / yr | 451.1 |
| replacement cost / yr (USD) | 27,068,954 |
| availability | 0.7777 |
| SEL \$/M-tokens (additive) | **2.21** |

### What the v0 SEL numbers say

- **SEL dominates the soft-error economics at the placeholder coefficients.** The additive SEL line (\$2.21/M-tokens, unmitigated) is more than an order of magnitude above the SEU-side headline of \$0.15/M-tokens. If these placeholders are anywhere near right, latch-up, not soft errors, is the cost driver.
- **Shielding barely helps.** Going from 0 to 200 cm of regolith moves the SEL rate from ~0.63 to ~0.44 events/device/yr (less than a factor of 2), versus the SEU rate which collapses by more than 10x over the same range. Contrast verified in `tests/env/test_sel_rate.py::test_shielding_has_limited_effect_on_sel`.
- **Mitigation is the lever.** `--survivability 0.99` (good current-limit detection + fast power-cycle) cuts the destructive rate ~100x and the SEL \$/M-tokens to ~\$0.017. This is why screening / mitigation, not more regolith, is the SEL design knob.
- **Peak SEP is catastrophic for an unmitigated fleet.** At `--peak-sep` the modeled per-device destructive rate exceeds one full outage-year, so availability floors at 0 and \$/M-tokens goes to infinity: an unmitigated commercial fleet does not survive a worst-case heavy-ion SEP event. This is the strongest argument in the model for hardware mitigation.

### SEL coefficients flagged for review (all PLACEHOLDERS)

Commercial GPUs (H100, B200) are not SEL-screened and publish no SEL cross-section. Every value below is an order-of-magnitude stand-in pending a vendor data sheet or a heavy-ion beam test, NOT a measured device parameter.

| Coefficient | v0 value | Status | Where it lives |
|---|---|---|---|
| Threshold LET (LET_th) | 8.0 MeV-cm^2/mg | Placeholder (soft commercial CMOS range) | `env/sel_rate.py` |
| Saturation cross-section (sigma_sat) | 1e-3 cm^2 | Placeholder (whole-die latch-up range) | `env/sel_rate.py` |
| Weibull width / exponent | 20 MeV-cm^2/mg / 2 | Placeholder | `env/sel_rate.py` |
| Heavy-ion ref flux / spectrum index | 5e-5 per (mGy/yr) / index 2 | Placeholder, tied to LND dose anchor | `env/sel_rate.py` |
| SEL shielding floor / weight | 0.7 / 0.3 | Placeholder (high-LET ions penetrate) | `env/sel_rate.py` |
| Latch-up survivability | 0.0 (all destructive) | Modeled parameter; mitigation pushes toward 1.0 | `env/sel_rate.py` |
| Destructive outage hours | ~6 months resupply | Placeholder | `economic/sel_economics.py` |
| Recoverable outage hours | ~3 min power-cycle | Placeholder | `economic/sel_economics.py` |

A v1 model should integrate a real differential LET spectrum (CREME96 / Nymmik GCR + measured SEP heavy-ion spectrum) against a beam-tested sigma_SEL(LET) curve.

## How to reproduce

```bash
.venv/bin/cosmo-regulus pareto --site connecting-ridge --quality 0.95
.venv/bin/cosmo-regulus sel --site connecting-ridge --shielding-cm 100
```

The first regenerates `experiments/01-pareto-baseline/result.png` and `points.csv`; the second prints the SEL readout above. Tests covering the underlying model live in `tests/economic/` and `tests/env/`; run with `.venv/bin/pytest -v`.
