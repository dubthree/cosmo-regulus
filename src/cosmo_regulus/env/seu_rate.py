"""Convert environment + shielding + GPU SKU into a per-GPU SEU rate lambda_SEU.

This is the load-bearing inference of the whole project. The formula:

    lambda_SEU [upsets/s] = SUM_i  phi_i(LET) * sigma_i(LET) * N_sensitive_bits

where:
- phi_i(LET) is the particle flux at linear energy transfer i (from env modules)
- sigma_i(LET) is the per-bit cross-section at that LET (from vendor / beam test data)
- N_sensitive_bits is GPU-SKU-specific (HBM capacity * bit count)

For HBM3 (commercial-GPU memory):
- ~96 GB per H100, ~144 GB per B200 (sensitive-bit count ~8e11 to 1.2e12 bits)
- Per-bit cross-section ~10^-14 cm^2/bit at relevant LET
- Representative lambda_SEU values (H100, lunar polar, Chang'E-4 LND anchor):
    quiet GCR, 0 cm shielding:    ~3.8e-2 upsets/s (~3,300/day)
    quiet GCR, 100 cm regolith:   ~1.9e-3 upsets/s (~164/day)
    peak SEP,  100 cm regolith:   ~19     upsets/s (~1.6M/day)  [Pareto worst-case]
    peak SEP,  0 cm shielding:    ~380    upsets/s (~33M/day)

For a 70B-param model at 2 bytes/param = 140 GB resident weights:
- Quiet sun: 1 to 100+ bit flips per day per model copy
- Moderate SEP event: 10^4+ per day

v0 model (first-cut, scalar)
----------------------------

We collapse the LET spectrum to a single effective particle flux derived from
the Chang'E-4 LND surface dose rate (Zhang et al. 2020), attenuated by the
shielding module. The conversion from dose rate (mGy(Si)/yr) to particle
fluence (particles/cm^2/s) uses a planning factor of ~5 protons/cm^2/s per
mGy(Si)/yr, consistent with GCR-dominated lunar surface conditions where
the Bartol GCR model predicts ~4 protons/cm^2/s above 10 MeV at solar minimum
(Mewaldt et al., ApJ 723:L1, 2010). This is a deliberate simplification --
the proper calculation integrates phi(E) * sigma(E) over the spectrum.

The per-bit cross-section is held at 1e-14 cm^2/bit (HBM3, order of magnitude
consistent with Project Suncatcher beam-test results on HBM2e/HBM3 modules,
Google 2025).

A v1 improvement should integrate the full LET spectrum and use process-node-
specific cross-section curves. See docs/limitations.md.
"""

from __future__ import annotations

from typing import TypedDict

from cosmo_regulus.env import shielding
from cosmo_regulus.env.change4_lnd import LND_SURFACE_DOSE_mGy_per_year

# HBM3 nominal per-bit cross-section (order of magnitude)
# First-cut value; the Suncatcher 2025 paper's beam-test data on HBM is the
# best public anchor and gives this order of magnitude.
HBM3_PER_BIT_CROSS_SECTION_cm2: float = 1e-14

# Effective particle flux per unit dose rate. First-cut conversion factor.
# Derived from: ~4-5 protons/cm^2/s above 10 MeV at lunar surface (Mewaldt 2010)
# combined with ~116 mGy(Si)/yr surface dose (Zhang 2020) yields ~5/116 ~= 0.04
# protons/cm^2/s per (mGy(Si)/yr). Inverting: 25 (mGy/yr) per (proton/cm^2/s).
# We use the forward direction for clarity.
EFFECTIVE_FLUX_per_dose_rate_per_cm2_per_s_per_mGy_per_yr: float = 0.04

# Peak SEP-event flux multiplier over quiet-GCR background.
# Used as the worst-case design point in the economic sweep.
SEP_BURST_MULTIPLIER: float = 1.0e4

# Seconds per year (Julian)
SECONDS_PER_YEAR: float = 365.25 * 24.0 * 3600.0

# Bytes per GB and bits per byte
BITS_PER_BYTE: int = 8
BYTES_PER_GB: int = 1024**3


class GPUSpec(TypedDict):
    hbm_gb: int
    process_nm: int


# GPU SKU registry (extensible)
GPU_SKU: dict[str, GPUSpec] = {
    "H100": {"hbm_gb": 96, "process_nm": 4},
    "B200": {"hbm_gb": 144, "process_nm": 4},
}


def _sensitive_bits(gpu_sku: str) -> int:
    """Total HBM bit count for the SKU."""
    if gpu_sku not in GPU_SKU:
        raise KeyError(f"Unknown GPU SKU {gpu_sku!r}; known: {list(GPU_SKU)}")
    hbm_gb = GPU_SKU[gpu_sku]["hbm_gb"]
    return hbm_gb * BYTES_PER_GB * BITS_PER_BYTE


def compute_seu_rate(
    shielding_cm: float,
    gpu_sku: str = "H100",
    sep_multiplier: float = 1.0,
) -> float:
    """Compute per-GPU lambda_SEU in upsets per second.

    First-cut scalar model -- see module docstring for the simplification.

    Parameters
    ----------
    shielding_cm
        Regolith berm thickness in cm.
    gpu_sku
        Key into ``GPU_SKU``; default ``"H100"``.
    sep_multiplier
        Multiplicative factor on flux to model SEP-event escalation
        (1.0 = background GCR; 1e4 = moderate-to-strong SEP event).
        See :func:`sep_event_multiplier`.

    Returns
    -------
    float
        Expected upset rate per GPU (s^-1) -- the rate parameter for a
        Poisson SEU process simulator.
    """
    transmitted = shielding.regolith_attenuation(shielding_cm)
    background_flux_per_cm2_per_s = (
        LND_SURFACE_DOSE_mGy_per_year * EFFECTIVE_FLUX_per_dose_rate_per_cm2_per_s_per_mGy_per_yr
    )
    flux_per_cm2_per_s = background_flux_per_cm2_per_s * transmitted * sep_multiplier
    n_bits = _sensitive_bits(gpu_sku)
    return flux_per_cm2_per_s * HBM3_PER_BIT_CROSS_SECTION_cm2 * n_bits


def sep_event_multiplier(t_hours: float) -> float:
    """First-cut piecewise SEP-event flux scaling.

    Quiet GCR background everywhere except for a 6-hour 10^4x burst starting
    at t = 12 h. This gives the adaptive scheduler something to react to in
    simulation without having to plug in real LASCO/GOES data yet.

    Returns
    -------
    float
        Multiplier in {1.0, 1e4}. A v1 model should read a real flux time
        series (LASCO CME catalog, GOES proton flux) and interpolate.
    """
    burst_start_hours = 12.0
    burst_end_hours = 18.0
    if burst_start_hours <= t_hours < burst_end_hours:
        return SEP_BURST_MULTIPLIER
    return 1.0


def peak_sep_multiplier() -> float:
    """Return the peak SEP-event flux multiplier (worst-case design point)."""
    return SEP_BURST_MULTIPLIER
