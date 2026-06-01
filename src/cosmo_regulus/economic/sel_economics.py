"""SEL-driven hardware attrition: replacement CapEx, downtime, availability, $/M-tokens.

This is the economic axis that the soft-error (SEU) Pareto deliberately does NOT
cover. SEU is mitigated by scrub + replicas + shielding and shows up as a quality
number. Single-event latch-up (SEL) is potentially destructive: an unmitigated
latch-up permanently removes a GPU from the fleet. That drives three costs the SEU
side never sees:

1. Replacement CapEx + launch: each destroyed GPU must be re-bought and re-launched.
2. Downtime: a latched part is offline (until power-cycled if recoverable, or
   permanently if destroyed), reducing delivered tokens.
3. A hard availability floor: no amount of ECC, scrubbing, or extra replicas brings a
   burned-out GPU back, and a regolith berm barely attenuates the high-LET ions that
   cause SEL (see :mod:`cosmo_regulus.env.sel_rate`).

This module turns a per-device destructive-SEL rate (events/yr) into a fleet-level
annual replacement count, an availability fraction, and an additive $/M-tokens line
that is kept SEPARATE from the SEU scrub/replica economics in
:mod:`cosmo_regulus.economic.tokens_per_dollar`.

v0 model (first-cut)
--------------------

    replacements_per_year = gpu_count * destructive_sel_per_device_per_year
    replacement_cost_per_year = replacements_per_year * (gpu_cost + gpu_mass * launch_per_kg)

    downtime_fraction = (sel_per_device_per_year * mean_outage_hours) / hours_per_year
    availability = 1 - downtime_fraction

    sel_cost_per_M_tokens = replacement_cost_per_year
                            / (effective_tok_per_s * availability * seconds_per_year) * 1e6

Mean outage hours is a modeled parameter: a destroyed part is out for the full
replace-and-relaunch lead time; a recoverable (mitigated) latch-up is out only for a
fast power-cycle. The replacement CapEx reuses the same planning numbers as the
token-cost model (gpu_cost, launch_cost_per_kg, gpu_mass) so the two axes stay
consistent. Mean outage hours and the recoverable-power-cycle time are first-cut
PLACEHOLDERS pending an operations model. This is a planning estimate, not a
reliability certification.
"""

from __future__ import annotations

from dataclasses import dataclass

from cosmo_regulus.economic.tokens_per_dollar import (
    DEFAULT_GPU_COST_USD,
    DEFAULT_GPU_MASS_KG,
    DEFAULT_LAUNCH_COST_USD_PER_KG,
    DEFAULT_TOK_PER_S_PER_GPU,
)

SECONDS_PER_YEAR: float = 365.25 * 24.0 * 3600.0
HOURS_PER_YEAR: float = 365.25 * 24.0

# Mean hours a destroyed GPU stays offline before replacement (re-buy + re-launch +
# install lead time). First-cut PLACEHOLDER. A lunar resupply cadence makes this long.
DEFAULT_DESTRUCTIVE_OUTAGE_HOURS: float = 24.0 * 180.0  # ~6 months resupply lead time

# Mean hours a *recovered* (mitigated) latch-up is offline: detection + power-cycle.
# First-cut PLACEHOLDER. Short, because the part survives.
DEFAULT_RECOVERABLE_OUTAGE_HOURS: float = 0.05  # ~3 minutes


@dataclass(frozen=True)
class SELEconomicResult:
    destructive_sel_per_device_per_year: float
    total_sel_per_device_per_year: float
    replacements_per_year: float
    replacement_cost_per_year_usd: float
    availability: float
    sel_cost_per_M_tokens_usd: float


def sel_economics(
    destructive_sel_per_device_per_year: float,
    total_sel_per_device_per_year: float,
    gpu_count: int,
    gpu_cost_usd: float = DEFAULT_GPU_COST_USD,
    launch_cost_per_kg_usd: float = DEFAULT_LAUNCH_COST_USD_PER_KG,
    gpu_mass_kg: float = DEFAULT_GPU_MASS_KG,
    tok_per_s_per_gpu: float = DEFAULT_TOK_PER_S_PER_GPU,
    destructive_outage_hours: float = DEFAULT_DESTRUCTIVE_OUTAGE_HOURS,
    recoverable_outage_hours: float = DEFAULT_RECOVERABLE_OUTAGE_HOURS,
) -> SELEconomicResult:
    """Fleet-level SEL replacement cost, availability, and additive $/M-tokens.

    Parameters
    ----------
    destructive_sel_per_device_per_year
        Permanent-loss SEL events per device per year (from
        :func:`cosmo_regulus.env.sel_rate.destructive_sel_rate_per_year`).
    total_sel_per_device_per_year
        All SEL events per device per year (destructive + recovered); the recovered
        complement still costs a short power-cycle outage. Must be >= destructive.
    gpu_count
        Fleet size (single replica's worth of GPUs).
    destructive_outage_hours, recoverable_outage_hours
        Mean offline time per destructive / recovered latch-up. PLACEHOLDERS.

    Returns
    -------
    SELEconomicResult
    """
    if gpu_count <= 0:
        raise ValueError(f"gpu_count must be positive, got {gpu_count}")
    if destructive_sel_per_device_per_year < 0:
        raise ValueError("destructive_sel_per_device_per_year must be non-negative")
    if total_sel_per_device_per_year < destructive_sel_per_device_per_year:
        raise ValueError(
            "total_sel_per_device_per_year must be >= destructive_sel_per_device_per_year"
        )

    recovered_per_device_per_year = (
        total_sel_per_device_per_year - destructive_sel_per_device_per_year
    )

    replacements_per_year = gpu_count * destructive_sel_per_device_per_year
    unit_replacement_cost = gpu_cost_usd + gpu_mass_kg * launch_cost_per_kg_usd
    replacement_cost_per_year = replacements_per_year * unit_replacement_cost

    # Per-device downtime fraction: destructive outages (long) + recovered outages (short).
    downtime_hours_per_device_per_year = (
        destructive_sel_per_device_per_year * destructive_outage_hours
        + recovered_per_device_per_year * recoverable_outage_hours
    )
    downtime_fraction = min(downtime_hours_per_device_per_year / HOURS_PER_YEAR, 1.0)
    availability = 1.0 - downtime_fraction

    effective_tok_per_s = gpu_count * tok_per_s_per_gpu * availability
    tok_per_year = effective_tok_per_s * SECONDS_PER_YEAR
    if tok_per_year <= 0:
        # Availability collapsed to zero (fleet permanently down); cost is undefined-large.
        sel_cost_per_M_tokens = float("inf")
    else:
        sel_cost_per_M_tokens = replacement_cost_per_year / tok_per_year * 1.0e6

    return SELEconomicResult(
        destructive_sel_per_device_per_year=destructive_sel_per_device_per_year,
        total_sel_per_device_per_year=total_sel_per_device_per_year,
        replacements_per_year=replacements_per_year,
        replacement_cost_per_year_usd=replacement_cost_per_year,
        availability=availability,
        sel_cost_per_M_tokens_usd=sel_cost_per_M_tokens,
    )
