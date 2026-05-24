"""Kg-of-shielding -> launched cost.

Two regimes:
- Regolith berm: free material on-site, but trades against rover deployment time.
  Cost is captured as "fraction of rover-fleet time consumed" * rover amortization.
- Aluminum equivalent: launched mass * $/kg-to-orbit. Direct cost line.

This module produces one input to the Pareto sweep: the "shielding axis."

v0 planning numbers
-------------------

- Regolith berm: $10/m^3 of moved regolith, lumping rover-time, energy, and
  amortization of the deployment fleet. This is a *very* coarse stand-in --
  no published ISRU rover throughput number exists yet for lunar regolith
  berm construction at scale. We use it as a planning placeholder and flag
  it as the largest first-cut assumption needing review.

- Aluminum equivalent: $3000/kg at Starship-class launch cadence. Consistent
  with the parent program's launch-cost assumption sheet.
"""

from __future__ import annotations

# First-cut planning rates; see module docstring.
REGOLITH_RATE_USD_per_m3: float = 10.0
LAUNCH_RATE_USD_per_kg: float = 3000.0

# Unit conversions
CM_PER_M: float = 100.0
M2_PER_CM2: float = 1.0e-4
G_PER_KG: float = 1000.0


def regolith_berm_deployment_cost(thickness_cm: float, area_m2: float) -> float:
    """Cost (USD) to deploy a regolith berm of given thickness over given area.

    Volume model: V = thickness * area; cost = V * planning rate.

    Example
    -------
    A 200 m^2 area at 50 cm thickness is 100 m^3, costing $1000 at the default
    $10/m^3 planning rate.
    """
    if thickness_cm < 0:
        raise ValueError(f"thickness_cm must be non-negative, got {thickness_cm}")
    if area_m2 < 0:
        raise ValueError(f"area_m2 must be non-negative, got {area_m2}")
    volume_m3 = (thickness_cm / CM_PER_M) * area_m2
    return volume_m3 * REGOLITH_RATE_USD_per_m3


def aluminum_shielding_cost(mass_g_per_cm2: float, area_m2: float) -> float:
    """Cost (USD) to launch aluminum shielding of given areal density over area.

    Total mass = areal_density * area; cost = mass_kg * $/kg-launch.
    """
    if mass_g_per_cm2 < 0:
        raise ValueError(f"mass_g_per_cm2 must be non-negative, got {mass_g_per_cm2}")
    if area_m2 < 0:
        raise ValueError(f"area_m2 must be non-negative, got {area_m2}")
    area_cm2 = area_m2 / M2_PER_CM2
    mass_g = mass_g_per_cm2 * area_cm2
    mass_kg = mass_g / G_PER_KG
    return mass_kg * LAUNCH_RATE_USD_per_kg
