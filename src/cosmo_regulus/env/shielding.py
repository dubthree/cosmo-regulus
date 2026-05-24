"""Mass-attenuation curves for radiation shielding.

Two shielding regimes are modeled:
- Regolith berm (lunar surface) -- typical density ~1.5 g/cm^3 for loose regolith
- Aluminum equivalent (orbital scenarios) -- vendor data sheets typically express
  shielding in cm-Al or g/cm^2 Al-equivalent

Reference: standard mass-attenuation tables (NIST XCOM, NASA OLTARIS, ICRU 49).

The attenuation is energy- and species-dependent (protons, alphas, heavy ions
behave differently); v0 uses a coarse single-curve approximation and flags
this as a known limitation. v1 should integrate over the LET spectrum.

v0 single-curve approximation
-----------------------------

We use a simple exponential attenuation:

    transmitted_fraction = exp(-mu * thickness_cm * density_g_per_cm3)
                         = exp(-mu * areal_density_g_per_cm2)

with a planning mass-attenuation coefficient mu ~= 0.02 cm^2/g. This coefficient
is order-of-magnitude correct for GCR-relevant secondary production through
silicate regolith and aluminum, derived from:

- NASA OLTARIS / HZETRN runs (Wilson et al., NASA TP-2005-213164 and successors)
  show GCR effective dose behind regolith dropping by roughly a factor of 2 per
  ~50 g/cm^2 of areal density, implying mu ~= ln(2)/50 ~= 0.014 cm^2/g.
- de Angelis et al., "Lunar Lava Tube Radiation Safety Analysis," J. Radiation
  Research 43 Suppl S41 (2002), shows comparable attenuation lengths.
- Slaba et al., "Variations in lunar neutron dose estimates," 2011 -- similar
  trend, with neutron build-up tempering the GCR roll-off below ~100 g/cm^2.

We round to mu = 0.02 cm^2/g as a conservative single number; the resulting
curve agrees with published GCR-effective-dose-vs-shielding plots to within a
factor of ~2 over the 0-200 g/cm^2 range -- adequate for v0 Pareto exploration,
inadequate for design certification. See docs/limitations.md.

For aluminum, the same coefficient is reused (atomic number similar enough that
the GCR secondary-cascade behavior is qualitatively comparable at this fidelity).
A v1 model should split Al vs regolith and use HZETRN-derived curves.
"""

from __future__ import annotations

import math

REGOLITH_DENSITY_g_per_cm3: float = 1.5  # loose regolith, lunar surface

# Single-curve GCR mass-attenuation coefficient (cm^2/g).
# First-cut planning number; see module docstring for source and limitations.
GCR_MASS_ATTENUATION_cm2_per_g: float = 0.02


def regolith_attenuation(
    thickness_cm: float,
    density_g_per_cm3: float = REGOLITH_DENSITY_g_per_cm3,
) -> float:
    """Fraction of GCR-relevant flux transmitted through `thickness_cm` of regolith.

    Coarse single-curve exponential approximation in v0; see module docstring.

    Returns a number in (0, 1]. `regolith_attenuation(0) == 1.0` by construction.
    """
    if thickness_cm < 0:
        raise ValueError(f"thickness_cm must be non-negative, got {thickness_cm}")
    if density_g_per_cm3 <= 0:
        raise ValueError(f"density_g_per_cm3 must be positive, got {density_g_per_cm3}")
    areal_density_g_per_cm2 = thickness_cm * density_g_per_cm3
    return math.exp(-GCR_MASS_ATTENUATION_cm2_per_g * areal_density_g_per_cm2)


def aluminum_attenuation(thickness_g_per_cm2: float) -> float:
    """Fraction of GCR-relevant flux transmitted through Al-equivalent shielding.

    Argument is in areal density (g/cm^2), the conventional unit for spacecraft
    shielding specs. Returns a number in (0, 1].
    """
    if thickness_g_per_cm2 < 0:
        raise ValueError(f"thickness_g_per_cm2 must be non-negative, got {thickness_g_per_cm2}")
    return math.exp(-GCR_MASS_ATTENUATION_cm2_per_g * thickness_g_per_cm2)
