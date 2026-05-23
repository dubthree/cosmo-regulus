"""Chang'E-4 Lunar Lander Neutron and Dosimetry (LND) data.

Primary source:
    Zhang et al., "First measurements of the radiation dose on the lunar surface,"
    Science Advances 6:eaaz1334 (2020).
    https://pmc.ncbi.nlm.nih.gov/articles/PMC7518862/

Headline measurement: 13.2 +/- 1 microGy/hr in Si on the lunar far-side surface,
or ~116 mGy(Si)/yr unshielded. Average quality factor <Q> ~= 4.3.

This is the *primary* environment reference. Every downstream lambda_SEU number
in this project must be traceable back to this measurement.

TODO:
- load_dose_timeseries(): pull the published dose-rate time series
- compute_let_spectrum(): derive LET spectrum from dose + quality factor
- reproduce_published_number(): regression test against 116 mGy(Si)/yr
"""

from __future__ import annotations

# Published headline numbers (Zhang et al. 2020)
LND_SURFACE_DOSE_RATE_uGy_per_hr: float = 13.2  # in silicon, +/- 1
LND_QUALITY_FACTOR: float = 4.3  # dimensionless

# Annual dose at unshielded surface, derived
LND_SURFACE_DOSE_mGy_per_year: float = (
    LND_SURFACE_DOSE_RATE_uGy_per_hr * 24 * 365.25 / 1000.0
)  # ~= 115.7 mGy(Si)/yr


def load_dose_timeseries():
    """Load the Chang'E-4 LND dose-rate time series.

    Returns a pandas DataFrame indexed by mission elapsed time.
    """
    raise NotImplementedError(
        "TODO: pull from published supplementary data or NTRS mirror"
    )


def reproduce_published_number() -> float:
    """Regression: should return ~= 116 mGy(Si)/yr from the loaded raw data."""
    raise NotImplementedError("TODO")
