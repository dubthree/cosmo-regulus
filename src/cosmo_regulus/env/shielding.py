"""Mass-attenuation curves for radiation shielding.

Two shielding regimes are modeled:
- Regolith berm (lunar surface) -- typical density ~1.5 g/cm^3 for loose regolith
- Aluminum equivalent (orbital scenarios) -- vendor data sheets typically express
  shielding in cm-Al or g/cm^2 Al-equivalent

Reference: standard mass-attenuation tables (NIST XCOM, NASA OLTARIS, ICRU 49).

The attenuation is energy- and species-dependent (protons, alphas, heavy ions
behave differently); v0 uses a coarse single-curve approximation and flags
this as a known limitation. v1 should integrate over the LET spectrum.

TODO:
- regolith_attenuation(thickness_cm, density_g_per_cm3): fraction transmitted
- aluminum_attenuation(thickness_g_per_cm2): same, for orbital cases
- attenuated_let_spectrum(spectrum, shielding): apply attenuation curve to a spectrum
"""

from __future__ import annotations

REGOLITH_DENSITY_g_per_cm3: float = 1.5  # loose regolith, lunar surface


def regolith_attenuation(
    thickness_cm: float,
    density_g_per_cm3: float = REGOLITH_DENSITY_g_per_cm3,
) -> float:
    """Fraction of GCR-relevant flux transmitted through `thickness_cm` of regolith.

    Coarse single-curve approximation in v0; see module docstring.
    """
    raise NotImplementedError("TODO")


def aluminum_attenuation(thickness_g_per_cm2: float) -> float:
    """Fraction of GCR-relevant flux transmitted through Al-equivalent shielding."""
    raise NotImplementedError("TODO")
