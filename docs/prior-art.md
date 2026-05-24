# Prior art (short summary)

This is a short summary. The **authoritative** prior-art recon for this project lives in [`../../radshield/prior-art.md`](../../radshield/prior-art.md) (the parent program package), with full citations, links, overlap percentages, and license notes for ~15 papers and 5 repositories.

## Top three to read first

1. **ReaLM** — Xie et al., DAC 2025. The closest *runnable* LLM-fault-tolerance artifact. Code: [PKU-SEC-Lab/ReaLM_DAC25](https://github.com/PKU-SEC-Lab/ReaLM_DAC25) (MIT). We cite its fault-model methodology; we do **not** depend on its ASIC error-detection assumption.

2. **SAVE** — Zheng et al., USENIX ATC 2025. Software-only fault tolerance for ML inference under GPU memory bit flips. Closest to our hardware target (commercial GPU, no special silicon). Read for the resilience-region methodology.

3. **Chang'E-4 Lunar Lander Neutron and Dosimetry (LND)** — Zhang et al., *Science Advances* 2020. First time-resolved dose-rate measurement on the lunar surface. Anchors our fault model; every downstream λ_SEU number is traceable back to this measurement rather than to CREME96 extrapolation.

## What we deliberately do NOT do

- **Fork r0nlt/Space-Radiation-Tolerant.** It is AGPL-3.0; ingesting it would force this project to AGPL-3.0 and would make any downstream commercial adoption (SpaceX, Starcloud, etc.) legally fraught. Its environment models are derived from public primary sources, which we use directly.
- **Reimplement ReaLM's ABFT primitives.** When we need to demonstrate detection/recovery in our adaptive scheduler experiments, we will either call into ReaLM as a dependency (license permitting at integration time) or implement minimal versions whose only purpose is to exercise the controller.
- **Claim "first open-source LLM SEU framework."** That framing was retired during the prior-art recon — too much has already been published. We claim the two specific gaps still surviving in the prior-art table.

## The two gaps that are still open

1. **Economic Pareto curve** linking shielding mass × replica count × scrubbing rate → \$/M-tokens at iso-quality, parameterized by orbit/surface location. Nobody has published this curve.

2. **Adaptive scheduler** that reads a live particle-flux signal and dials tolerance primitives in real time, with SEP-event-mode escalation. Primitives exist piecemeal; the controller does not.

Both gaps are small but real, and both are directly useful to anyone designing a flight system (lunar surface or LEO orbital).

## Naming note

The natural name "RadShield" is taken by Wang et al., ASPLOS 2026 — a CPU-side SEU/SEL framework targeting SmallSats and Perseverance compute. This project is GPU-side and LLM-targeted; the projects do not compete, but to avoid the name collision this project is published as `cosmo-regulus`.
