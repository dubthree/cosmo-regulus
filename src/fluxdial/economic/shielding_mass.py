"""Kg-of-shielding -> launched cost.

Two regimes:
- Regolith berm: free material on-site, but trades against rover deployment time.
  Cost is captured as "fraction of rover-fleet time consumed" * rover amortization.
- Aluminum equivalent: launched mass * $/kg-to-orbit. Direct cost line.

This module produces one input to the Pareto sweep: the "shielding axis."

TODO:
- regolith_berm_deployment_cost(thickness_cm, area_m2, rover_hr_per_m3, rover_cost_per_hr)
- aluminum_shielding_cost(mass_g_per_cm2, area_m2, dollars_per_kg)
"""

from __future__ import annotations


def regolith_berm_deployment_cost(thickness_cm: float, area_m2: float) -> float:
    raise NotImplementedError("TODO")


def aluminum_shielding_cost(mass_g_per_cm2: float, area_m2: float) -> float:
    raise NotImplementedError("TODO")
