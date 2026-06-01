# cosmo-regulus

**Adaptive radiation-tolerance scheduling and an economic Pareto curve for commercial-GPU LLM inference under measured space-radiation dose.**

---

## What this is

A small Python library and CLI that answers two questions, quantitatively:

1. **Economic Pareto question.** For a given orbit / surface location, shielding mass, and target output quality, what combination of replica count and weight-scrubbing rate minimizes \$/M-tokens?
2. **Adaptive scheduling question.** Given a live (or simulated) particle-flux signal, what policy of detection + recovery primitives keeps quality above threshold X with throughput cost below Y%, across both quiet sun and SEP events?

**The output is a curve and a controller, not a claim. Engineers argue with curves.**

## Plain-language explanation

**The problem in one sentence:** Space radiation silently flips bits in computer
memory, which makes running AI models in space unreliable and expensive to
protect. Nobody has published a rigorous cost comparison of the different
protection strategies.

**What radiation actually does to a computer on the Moon:**
The Moon has no magnetic field and no atmosphere. Galactic cosmic rays (high-
energy particles from distant supernovae) rain down continuously. Solar storms
occasionally spike the particle count by a factor of 10,000. When one of these
particles passes through a memory chip, it can flip a stored bit from 0 to 1 or
vice versa. On Earth, servers are shielded by kilometers of atmosphere and
Earth's magnetic field; on the Moon, there is nothing. A 70-billion-parameter
AI model stores roughly 140 gigabytes of data in memory (approximately
a trillion bits). Even a low upset rate produces meaningful errors over time.

**Why this matters now:**
The economics of commercial launch have dropped far enough that putting compute
hardware on the Moon is no longer science fiction. If you can run AI inference
from the lunar surface, you gain access to enormous solar power at polar sites, more stable
thermal conditions than equatorial lunar sites, and physical separation from
Earth's increasingly congested data center footprint. But the radiation problem has to be solved economically
to make it viable.

**The three tools for protecting AI inference from radiation, and the tradeoff:**
1. **Shielding.** Pile material (lunar regolith, aluminum) between the
   radiation source and the hardware. More shielding means fewer bit flips.
   Using the Moon's own surface dirt (regolith) is essentially free material;
   you just need rovers to move it. Launched aluminum costs ~$3,000/kg to
   deliver to the lunar surface.
2. **Redundancy (replicas).** Run two or three independent copies of the same
   computation and compare answers. If one copy gets corrupted, the others
   outvote it. More copies means more hardware, which means higher cost.
3. **Scrubbing.** Periodically refresh memory from a known-good copy to erase
   accumulated errors before they cause problems. Scrubbing costs throughput
   downtime (brief pauses to check and correct memory).

Each of these levers has a cost. The question nobody had answered quantitatively
before this project: **given a target reliability level, what combination of
shielding + replicas + scrubbing minimizes your cost per AI token delivered?**

**What this project produces:**
A curve. Given any AI inference facility design for the lunar surface, this
software sweeps all combinations of shielding thickness, replica count, and
scrub frequency, scores each combination for reliability using measured
radiation data from the Chang'E-4 lunar lander (which made the first
time-resolved dose-rate measurements from the lunar surface), and identifies the
cost-efficient frontier.

The first result: **100 cm of piled regolith around a single GPU cluster costs
about $2,000 in rover time and delivers AI inference at roughly $0.15 per
million tokens** -- competitive with terrestrial cloud providers. Buying
reliability through redundancy instead (three GPU replicas, less shielding)
costs about three times as much per token for similar reliability.

**Why this is relevant:**
This is part of the centradiant.space lunar thermal management strategy. Lunar
compute economics only work if the radiation problem is solved cheaply. This
project provides the quantitative answer to "how cheap, and which approach?"
before any hardware is committed -- so that capital is spent on the right
protection strategy.

**What this project is not:** It is not a flight qualification. It does not
replace a real beam test on actual hardware. The numbers it produces are
engineering planning estimates, grounded in the best publicly available
radiation measurements, that tell you the right order of magnitude and which
strategy wins before you spend hundreds of millions of dollars finding out the
hard way.

---

## What this is *not*

- Not a from-scratch LLM-fault-tolerance framework. That ground is already well covered (see [`docs/prior-art.md`](docs/prior-art.md)); this project is an additive layer.
- Not a proof of flight-grade radiation tolerance. Software fault injection grounded in published beam-test cross-sections and measured surface-dose data is not the same as a real beam test on the actual hardware.
- Not a competitor to ReaLM, SAVE, RedNet, or Suncatcher. It cites and depends conceptually on all of them.

## Contributions (what is genuinely new)

| # | Contribution | Why it isn't already done |
|---|---|---|
| 1 | **Economic Pareto curve** linking shielding mass × replica count × scrubbing rate → \$/M-tokens at iso-quality, parameterized by orbit/surface location. | No published work draws this curve. Commercial analyses (e.g., Suncatcher economics) discuss launch costs in isolation; academic work doesn't connect them to the tolerance-knob trade-off. |
| 2 | **Adaptive scheduler** that reads a live (simulated) particle-flux signal and dials tolerance primitives — replica count, scrub interval, range guards, voting quorum — in real time. SEP-event-mode escalation. | Primitives exist piecemeal in literature (ATTNChecker, ReaLM, FT-Transformer); the controller that turns environment data into a real-time tolerance policy is unbuilt. |

## What this builds on (cited foundations)

| Source | Role |
|---|---|
| **ReaLM** — Xie et al., DAC 2025. [arXiv:2503.24053](https://arxiv.org/abs/2503.24053), [code (MIT)](https://github.com/PKU-SEC-Lab/ReaLM_DAC25) | LLM-inference fault-model methodology. Cited, not forked (scope mismatch: ReaLM assumes ASIC error detection, we assume plain commercial GPUs). |
| **SAVE** — Zheng et al., USENIX ATC 2025. [USENIX](https://www.usenix.org/conference/atc25/presentation/zheng) | Closest hardware target: software-only fault tolerance on commodity GPUs. Methodology reference. |
| **RedNet** — Wang, Qiu et al., 2024. [arXiv:2407.11853](https://arxiv.org/abs/2407.11853) | Closest published space-environment → AI-inference bridge (DNN, not LLM). |
| **Google Project Suncatcher** — Nov 2025. [paper](https://services.google.com/fh/files/misc/suncatcher_paper.pdf) | Empirical TPU + AMD-host beam-test data; sanity check on our HBM cross-section assumptions. |
| **Chang'E-4 LND** — Zhang et al., *Science Advances* 2020. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7518862/) | **Primary anchor.** First time-resolved dose-rate measurement on the lunar surface (~116 mGy(Si)/yr unshielded). Every downstream λ_SEU number is traceable to this measurement, not to CREME96 extrapolation. |
| **LRO CRaTER** — Mazur et al., *Space Weather* 2011. [AGU](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2010SW000641) | Secondary anchor; cross-checks Chang'E-4 within ~15%. Orbital-comparison branch. |

More detail on what we cite and what we deliberately don't do: [`docs/prior-art.md`](docs/prior-art.md).

Unfamiliar terms or acronyms: [`docs/GLOSSARY.md`](docs/GLOSSARY.md).

## Quickstart

```bash
# Install (editable, with dev extras)
pip install -e ".[dev]"

# Verify install
cosmo-regulus --version

# Compute the first-cut Pareto curve for the lunar polar baseline
cosmo-regulus pareto --site connecting-ridge --quality 0.95
```

Output (writes `experiments/01-pareto-baseline/result.png` + `points.csv`):

![Economic Pareto curve](experiments/01-pareto-baseline/result.png)

```
3 Pareto-optimal points (of 84 evaluated) at quality >= 0.95:

 shielding_cm  replicas   scrub_h   quality     shield_$      $/M-tok
---------------------------------------------------------------------
          100         1     168.0    0.9627         2000         0.15
           50         2     168.0    0.9755         1000         0.30
           25         3     168.0    0.9723          500         0.46
```

**First-cut numbers**, anchored on Zhang 2020 Chang'E-4 LND dose data; cross-section and several rate constants are planning placeholders. See [`docs/results.md`](docs/results.md) for the full readout, the assumptions ledger, and what shifts in v1.

The `simulate` subcommand (adaptive scheduler) and `env validate` (LND-data reproduction) are still scaffolded -- they will return "not yet implemented."

### Single-event latch-up (SEL): the destructive failure mode

The Pareto curve above is a *soft-error* (SEU) story: bit flips that ECC, weight scrubbing, and replica voting can recover. **Single-event latch-up (SEL) is a different and potentially destructive failure.** A heavy ion above a device LET threshold can trigger a parasitic latch-up that permanently burns out an unscreened commercial part. Two facts make it economically distinct:

- **SEL is not mitigated by ECC, scrubbing, or replicas.** Voting three corrupted-but-alive GPUs does nothing about a fourth that latched up and died.
- **A regolith berm does not stop it.** The high-LET galactic-cosmic-ray iron-group tail that dominates the SEL-relevant LET spectrum is highly penetrating; adding regolith mostly produces secondary fragments. The model floors high-LET transmission well above zero, the opposite of the SEU channel where the bulk proton flux attenuates roughly exponentially.

SEL therefore drives a permanent hardware-replacement rate (CapEx + relaunch), a downtime line, and a hard availability floor, an economic axis separate from the SEU scrub/replica trade.

```bash
# Per-device SEL rate, fleet replacement count, availability, additive $/M-tokens
cosmo-regulus sel --site connecting-ridge --shielding-cm 100

# Worst-case peak-SEP heavy-ion flux
cosmo-regulus sel --site connecting-ridge --shielding-cm 100 --peak-sep

# With on-board mitigation (current-limit detection + fast power-cycle) recovering 99%
cosmo-regulus sel --site connecting-ridge --shielding-cm 100 --survivability 0.99
```

**Model:** per-device SEL rate is the integrated heavy-ion flux above the device threshold LET convolved with a saturating Weibull SEL cross-section (`env/sel_rate.py`); the fleet replacement rate, availability, and additive $/M-tokens follow in `economic/sel_economics.py`. The `--survivability` parameter models mitigation: `0.0` means every latch-up is destructive (unmitigated commercial part), `1.0` means all are recovered by a power-cycle.

**Every device coefficient is a first-cut PLACEHOLDER** (threshold LET 8.0 MeV-cm^2/mg, saturation cross-section 1e-3 cm^2, Weibull width 20 / exponent 2, survivability 0.0). Commercial GPUs are not SEL-screened and publish no SEL cross-section; these are order-of-magnitude stand-ins pending vendor data or a heavy-ion beam test, not measured device parameters. This is a planning model, not flight certification. See [`docs/results.md`](docs/results.md) and [`docs/limitations.md`](docs/limitations.md).

## Repository layout

```
cosmo-regulus/
├── README.md                              ← this file
├── LICENSE                                ← Apache-2.0
├── pyproject.toml
├── docs/
│   ├── architecture.md                    what's added, how it depends on others
│   ├── prior-art.md                       what we cite and what we deliberately don't do
│   ├── limitations.md                     page-1 honest list
│   ├── results.md                         v0 numbers, assumptions ledger, reproduction steps
│   └── GLOSSARY.md                        every acronym, unit, and concept defined
├── src/cosmo_regulus/
│   ├── env/                               measured space dose → per-GPU λ_SEU
│   │   ├── change4_lnd.py                 Chang'E-4 LND ground-truth parsing
│   │   ├── crater.py                      LRO CRaTER cross-check
│   │   ├── shielding.py                   regolith / Al-equivalent attenuation
│   │   ├── seu_rate.py                    (env, shielding, SKU) → λ_SEU (soft errors)
│   │   └── sel_rate.py                    heavy-ion LET spectrum → SEL events/yr (latch-up)
│   ├── policy/                            ← contribution #2: adaptive scheduler
│   │   ├── adaptive.py                    the controller
│   │   ├── primitives.py                  detection + recovery primitive interfaces
│   │   └── sep_event.py                   burst-mode escalation
│   ├── economic/                          ← contribution #1: economic Pareto
│   │   ├── pareto.py                      the headline curve builder
│   │   ├── tokens_per_dollar.py           cost-per-M-tokens model (SEU economics)
│   │   ├── shielding_mass.py              kg-of-shielding → launched cost
│   │   └── sel_economics.py               SEL → replacement CapEx, availability, $/M-tokens
│   └── cli.py
├── data/env/                              measured-data sourcing notes (SOURCE.md scaffolds)
├── experiments/
│   └── 01-pareto-baseline/                committed baseline run (result.png + points.csv)
└── tests/                                 mirror of src layout
    ├── env/                               test_change4_lnd, test_seu_rate, test_shielding
    ├── economic/                          test_pareto, test_shielding_mass, test_tokens_per_dollar
    ├── policy/                            (scaffold)
    ├── test_cli.py                        pareto subcommand end-to-end
    └── test_smoke.py
```

## Limitations (read this first)

1. **Simulation, not flight test.** Software bit injection grounded in published cross-sections is not radiation. A real beam test on the target GPU can shift any number by factors.
2. **HBM only.** Compute-unit transient faults (Tensor Cores, register files, instruction cache) not modeled in v0.
3. **Latch-up (SEL) modeled on placeholder coefficients.** SEL is now a separate, potentially destructive failure mode (see the SEL section below), but every device coefficient is a first-cut placeholder pending vendor / beam-test data.

Full list: [`docs/limitations.md`](docs/limitations.md).

## License

Apache-2.0. See [`LICENSE`](LICENSE).

Chosen specifically because AGPL would be a poison pill for commercial adoption: a proprietary stack cannot inherit the AGPL obligation. Apache-2.0's explicit patent grant matters at scale.

## Acknowledgments

Built as part of the [centradiant.space](https://centradiant.space) lunar thermal management strategy. The economic Pareto curve is what enables the "compute revenue anchors the cascade" thesis; the adaptive scheduler is what makes commercial-GPU lunar compute survivable over a 25-year design life.

## Status

Pre-alpha. **First end-to-end Pareto pipeline lands at this commit** -- see [`docs/results.md`](docs/results.md) for the v0 numbers. Next rungs: adaptive scheduler (`policy/`), and grounding the env model in the actual Chang'E-4 LND time series rather than the published aggregate. See [`docs/architecture.md`](docs/architecture.md) for the build sequence.
