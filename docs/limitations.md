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

## 3. Latch-up (SEL) modeled, but on placeholder device coefficients

Single-event latch-up (SEL) is now modeled as a separate, potentially destructive failure mode (`env/sel_rate.py` + `economic/sel_economics.py`, surfaced via `cosmo-regulus sel`). It is treated distinctly from soft errors: SEL is NOT mitigated by ECC, scrubbing, or replicas, and a thick regolith berm barely attenuates the high-LET heavy ions that cause it (the model floors high-LET transmission well above zero). SEL therefore drives permanent hardware attrition, a replacement-CapEx line, and a hard availability floor.

What is still a limitation: every device SEL coefficient (threshold LET, saturation cross-section, Weibull width/exponent, latch-up survivability) is an explicit first-cut PLACEHOLDER. Commercial GPUs (H100, B200) are not SEL-screened and publish no SEL cross-section, so these are order-of-magnitude stand-ins, not measured device parameters. The heavy-ion LET spectrum is collapsed to a scalar-integral evaluation rather than integrated differentially. Mitigation (current-limit detection + fast power-cycle) is a single modeled parameter (`latchup_survivability`): unmitigated SEL is destructive, mitigation can recover a fraction of it. Real numbers require a vendor data sheet or a heavy-ion beam test (LBNL / TAMU). This is a planning model, not flight certification.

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

---

**Listing these strengthens the work**, not weakens it. A reviewer who sees these on page one knows what is and is not being claimed. The work that *doesn't* state its limits is the work to be suspicious of.
