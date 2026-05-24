"""Tests for `cosmo_regulus.env.change4_lnd` — Chang'E-4 LND dose reproduction.

These tests are the regression contract for the env model. Every time we change
how the LND data is parsed or interpreted, the published anchor numbers from
Zhang et al. 2020 must still reproduce.

xfail-marked tests describe expected behavior for functions not yet implemented.
When the function is implemented and starts passing, `strict=True` turns the
unexpected pass into a hard failure — that's the signal to remove the marker
and lock in the new behavior. Test-first development; the test is the contract.
"""

import pytest

from cosmo_regulus.env import change4_lnd


def test_published_constants_are_present():
    """The published headline numbers from Zhang et al. 2020 must be present and unchanged."""
    assert change4_lnd.LND_SURFACE_DOSE_RATE_uGy_per_hr == 13.2
    assert change4_lnd.LND_QUALITY_FACTOR == 4.3
    # Derived annual dose: 13.2 uGy/hr * 24 * 365.25 / 1000 ~= 115.7 mGy/yr
    assert 115.0 < change4_lnd.LND_SURFACE_DOSE_mGy_per_year < 116.5


@pytest.mark.xfail(
    reason="load_dose_timeseries() is a stub; remove this marker once implemented",
    strict=True,
    raises=NotImplementedError,
)
def test_dose_timeseries_loads_non_empty():
    """`load_dose_timeseries()` must return a non-empty time series.

    The exact return type (pandas DataFrame, numpy structured array, etc.) is
    left to the implementer — adjust this assertion when the contract is fixed.
    """
    ts = change4_lnd.load_dose_timeseries()
    assert ts is not None
    assert len(ts) > 0


@pytest.mark.xfail(
    reason="reproduce_published_number() is a stub; remove this marker once implemented",
    strict=True,
    raises=NotImplementedError,
)
def test_reproduce_published_number_within_5pct():
    """Deriving the annual dose from raw LND time-series data must land within
    ±5% of the published 116 mGy(Si)/yr. This is the 'show your work' test —
    without it, every downstream lambda_SEU number is suspect.
    """
    derived_mGy_per_year = change4_lnd.reproduce_published_number()
    expected = change4_lnd.LND_SURFACE_DOSE_mGy_per_year
    relative_error = abs(derived_mGy_per_year - expected) / expected
    assert relative_error < 0.05, (
        f"Derived {derived_mGy_per_year:.1f} mGy/yr differs from published "
        f"{expected:.1f} mGy/yr by {relative_error * 100:.1f}% (>5% tolerance)"
    )
