# Architecture

## What this project is, in three sentences

`cosmo-regulus` is the additive layer that turns existing commercial-GPU LLM-inference fault-tolerance work into a usable answer for two questions: *"what does this cost in dollars per million tokens for a given orbit and shielding budget?"* and *"how should the tolerance policy adapt in real time to changing space-radiation conditions?"* It does not reimplement what ReaLM, SAVE, or RedNet already do; it sits on top of them and adds the economic and control-theoretic pieces nobody has published. The fault model is anchored on **measured** lunar-surface dose (Chang'E-4 LND, 2020) and orbital dose (LRO CRaTER, 2011), not extrapolated from CREME96.

## Module layout and responsibilities

```
src/cosmo_regulus/
├── env/
│   ├── change4_lnd.py       Parse Chang'E-4 LND dose-rate measurements → LET spectrum
│   ├── crater.py            LRO CRaTER cross-check; orbital reference branch
│   ├── shielding.py         Mass-attenuation through regolith and Al equivalent
│   └── seu_rate.py          (env, shielding, GPU SKU) → per-GPU λ_SEU upsets/s
│
├── policy/                  ← Contribution #2: adaptive scheduling
│   ├── primitives.py        Thin interface over detection + recovery primitives
│   ├── sep_event.py         Burst-mode detection from incoming particle-flux signal
│   └── adaptive.py          The controller: reads λ_SEU estimate, dials primitives
│
└── economic/                ← Contribution #1: the economic Pareto curve
    ├── tokens_per_dollar.py Cost-per-M-tokens model: hardware + launch + ops amortization
    ├── shielding_mass.py    kg-of-shielding × $/kg-to-orbit → cost line
    └── pareto.py            Sweeps (shielding, replicas, scrub) space; outputs frontier
```

## Data flow

```
[measured dose data]                  [GPU SKU + workload]
     change4_lnd.py                       seu_rate.py
        crater.py                              │
           │                                   │
           └────► shielding.py ────► seu_rate.py ────► λ_SEU
                                                          │
                              ┌───────────────────────────┴─────────────────────────┐
                              ▼                                                     ▼
                       policy/adaptive.py                                  economic/pareto.py
                  (dials primitives in real time                    (sweeps tolerance settings,
                   based on current λ estimate;                      finds frontier in
                   escalates on SEP events)                          shielding × replicas × scrub)
                              │                                                     │
                              ▼                                                     ▼
                  output: tolerance policy                       output: \$/M-tokens iso-quality curve
                  (replica count, scrub interval,                (the headline result)
                   detection thresholds)
```

## How this differs from existing work

| Existing work | What it does | What we add on top |
|---|---|---|
| **ReaLM** | Statistical ABFT for LLM inference (assumes ASIC error detection) | We evaluate the policy space *without* assuming custom silicon |
| **SAVE** | Software-only ML inference fault tolerance under GPU memory bit flips | We add the environment model and the economic frame |
| **RedNet** | Application-aware tolerance for orbital DNN inference (CNN/DNN, not LLM) | We extend to modern LLMs and to commercial GPUs specifically |
| **Suncatcher** | Empirical TPU + AMD-host beam-test data | We use it as a sanity check on HBM cross-section assumptions; we don't reproduce a beam test |

## Build sequence (the path to first results)

1. **`env/` first.** Reproduce the Chang'E-4 LND dose number (~116 mGy(Si)/yr) from first principles. This is the "show your work" experiment; without it, every downstream number is suspect.
2. **`env/seu_rate.py`.** Translate (LET spectrum, shielding, HBM3 cross-section) → per-GPU λ_SEU. Cross-check against Suncatcher beam-test results.
3. **`economic/pareto.py`.** Stand up the cost model and sweep one frontier (lunar polar, fixed quality threshold, varying shielding and replicas). This is the headline result; everything else supports it.
4. **`policy/adaptive.py`.** Build the controller, test against simulated environment time-series including SEP events. Compare to a static policy as baseline.
5. **`docs/results.md`** auto-generates the headline charts from experiments.

Earlier rungs unblock later ones; do not try to build in reverse order.

## License posture

**Apache-2.0.** Chosen specifically because:
- **AGPL is a poison pill for SpaceX adoption.** A commercial proprietary stack cannot inherit the AGPL obligation. This rules out forking r0nlt/Space-Radiation-Tolerant.
- **MIT is fine but lacks Apache's explicit patent-grant clause**, which matters when the upstream consumers are at scale.

## Cross-references to the parent program

This project lives inside the larger `spacexai-mission/` program package:

- [`../../README.md`](../../README.md) — program top-level index
- [`../../01-unified-plan.md`](../../01-unified-plan.md) — unified program plan; §6 motivates this project as the load-bearing assumption-validator for the commercial-GPU lunar compute bet
- [`../../radshield/plan.md`](../../radshield/plan.md) — the original demonstrator plan (this project is the pivoted, scope-tightened execution of that plan)
- [`../../radshield/prior-art.md`](../../radshield/prior-art.md) — full prior-art recon
- [`../../engineering/gpu-radiation-analysis.md`](../../engineering/gpu-radiation-analysis.md) — independent grounding work on the measured-dose anchors
