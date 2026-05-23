# Limitations

Read this first. Honest enumeration of what this project does NOT claim.

## 1. Simulation, not flight test

Software bit injection grounded in published cross-sections and measured surface dose is **not** radiation testing. The mapping from particle flux to per-GPU SEU rate uses:
- Published HBM3 cross-sections from beam tests (~10⁻¹⁴ cm²/bit at relevant LET)
- Lunar polar surface dose measurements from Chang'E-4 LND
- Cross-check against LRO CRaTER (orbital) and Suncatcher (LEO TPU beam test)

A real beam test on the target GPU (H100, B200, or successor) at LBNL or TAMU can shift any of these numbers by factors. **Numbers reported here are model-grade, not flight-grade.** Treat them as engineering estimates, not certifications.

## 2. HBM only

Only HBM (High-Bandwidth Memory) faults are modeled in v0. Out of scope:
- **Compute-unit (Tensor Core / SM) transient faults** — cross-sections are ~10× smaller than HBM, but non-zero. Documented as a v1 candidate.
- **Register file upsets** — much smaller cross-section, very fast turnover. Negligible at first order; not modeled.
- **Instruction cache faults** — small target, but a single flip can corrupt control flow. Not modeled.

## 3. Latch-up not addressed

Single-event latch-up (SEL) is potentially destructive and must be handled in hardware (current-limit detection + power-cycle). This project assumes upstream hardware mitigation exists; it does not model SEL detection or response.

## 4. Single GPU only

Tensor-parallel and pipeline-parallel inference introduce additional fault domains (NVLink corruption, inter-GPU coordination faults). These are not modeled. Multi-GPU is a v1 extension.

## 5. Total Ionizing Dose (TID) coarsely modeled

Cumulative dose driving slow degradation of memory reliability over the 25-year design life is sketched in `env/seu_rate.py` as a multiplier on the upset cross-section. Full TID modeling (which requires vendor data sheets that are often proprietary) is out of scope.

## 6. Workload model is inference-only

LLM training under radiation is a different problem with different failure modes (gradient corruption can poison weights permanently; training runs are much longer than a single forward pass; cross-replica synchronization adds complexity). Out of scope.

## 7. No hardware-in-the-loop validation

The strongest version of this work would include a single HBM-based GPU subjected to a proton or heavy-ion beam at LBNL or TAMU, with the real measured SEU rate compared to our model's prediction. That is a SpaceX-budget experiment, not a personal-project one. **What we publish here is the falsifiable model; the validation belongs to whoever does the beam test next.**

## 8. Extrapolation from 7B–8B to 70B+

Experiments will run Llama 3.1 8B or Qwen 7B on consumer GPUs (24–48 GB). Behavior at 70B+ or frontier scale is extrapolated linearly. Real behavior may differ; documented in the experiments folder.

## 9. Project name is a placeholder

`cosmo-regulus` is a working title chosen to avoid the conflict with the ASPLOS 2026 "RadShield" paper. The real name will be chosen before any public release. Any artifact references to `cosmo-regulus` should be considered provisional.

---

**Listing these strengthens the work**, not weakens it. A reviewer who sees these on page one knows what is and is not being claimed. The work that *doesn't* state its limits is the work to be suspicious of.
