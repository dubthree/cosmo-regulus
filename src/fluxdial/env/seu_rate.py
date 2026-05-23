"""Convert environment + shielding + GPU SKU into a per-GPU SEU rate lambda_SEU.

This is the load-bearing inference of the whole project. The formula:

    lambda_SEU [upsets/s] = SUM_i  phi_i(LET) * sigma_i(LET) * N_sensitive_bits

where:
- phi_i(LET) is the particle flux at linear energy transfer i (from env modules)
- sigma_i(LET) is the per-bit cross-section at that LET (from vendor / beam test data)
- N_sensitive_bits is GPU-SKU-specific (HBM capacity * bit count)

For HBM3 (commercial-GPU memory):
- ~96 GB per H100, ~144 GB per B200 (sensitive-bit count ~10^12 to 10^13)
- Per-bit cross-section ~10^-14 cm^2/bit at relevant LET
- Combined order of magnitude: 10^-6 to 10^-4 upsets/GPU/s at lunar polar surface
  behind nominal shielding, depending on solar conditions.

For a 70B-param model at 2 bytes/param = 140 GB resident weights:
- Quiet sun: 1 to 100+ bit flips per day per model copy
- Moderate SEP event: 10^4+ per day

TODO:
- compute_seu_rate(env, shielding, gpu_sku) -> float (upsets/s)
- sep_event_multiplier(t): time-dependent SEP scaling
- tid_degradation_multiplier(years): slow degradation of cross-section over lifetime
"""

from __future__ import annotations
from typing import TypedDict

# HBM3 nominal per-bit cross-section (order of magnitude)
HBM3_PER_BIT_CROSS_SECTION_cm2: float = 1e-14


class GPUSpec(TypedDict):
    hbm_gb: int
    process_nm: int


# GPU SKU registry (extensible)
GPU_SKU: dict[str, GPUSpec] = {
    "H100": {"hbm_gb": 96, "process_nm": 4},
    "B200": {"hbm_gb": 144, "process_nm": 4},
}


def compute_seu_rate(
    env_spectrum,
    shielding_cm: float,
    gpu_sku: str = "H100",
) -> float:
    """Compute per-GPU lambda_SEU in upsets per second.

    Returns a single scalar rate suitable for a Poisson process simulator.
    """
    raise NotImplementedError(
        "TODO: integrate spectrum * cross_section * sensitive_bits"
    )
