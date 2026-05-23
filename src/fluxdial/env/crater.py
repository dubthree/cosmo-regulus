"""LRO Cosmic Ray Telescope for the Effects of Radiation (CRaTER) data.

Primary source:
    Mazur et al., "The longitudinal distribution of dose at lunar altitudes,"
    Space Weather 9:S07002 (2011).
    https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2010SW000641

Reports ~130 mGy(Si)/yr behind <2 cm Al in lunar orbit, cross-checking
the Chang'E-4 LND surface measurement within ~15%.

Used as: secondary anchor; orbital-comparison branch of the fault model.

TODO:
- load_dose_dataset(): pull CRaTER public dataset
- cross_check_with_lnd(): consistency test between orbital and surface measurements
"""

from __future__ import annotations

# Published headline number (Mazur et al. 2011)
CRATER_LUNAR_ORBIT_DOSE_mGy_per_year: float = 130.0  # behind <2 cm Al


def cross_check_with_lnd() -> bool:
    """Sanity check: orbital CRaTER and surface Chang'E-4 LND should agree within ~15%."""
    raise NotImplementedError("TODO")
