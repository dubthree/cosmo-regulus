"""Tests for `cosmo_regulus.env.change4_lnd` — Chang'E-4 LND dose reproduction.

These tests are the regression contract for the env model. Every time we change
how the LND data is parsed or interpreted, the published anchor numbers from
Zhang et al. 2020 must still reproduce.

`test_reproduce_from_table1_aggregate` is the pipeline regression test that
runs today without the CSV. It passes `_table1_aggregate_ts()` (a synthetic
single-row array built from the Table 1 headline value) through the arithmetic
pipeline and checks it lands within 0.5% of the published constant. This is
the "show your work" anchor that runs in CI unconditionally.

xfail-marked tests describe expected behavior that is blocked on the absent
CSV file (`data/env/change4_lnd_dose_timeseries.csv`). When the CSV lands and
those functions start passing, `strict=True` turns the unexpected pass into a
hard failure — that's the signal to remove the marker and lock in the new
behavior.
"""

import pytest

from cosmo_regulus.env import change4_lnd


def test_published_constants_are_present():
    """The published headline numbers from Zhang et al. 2020 must be present and unchanged."""
    assert change4_lnd.LND_SURFACE_DOSE_RATE_uGy_per_hr == 13.2
    assert change4_lnd.LND_QUALITY_FACTOR == 4.3
    # Derived annual dose: 13.2 uGy/hr * 24 * 365.25 / 1000 ~= 115.7 mGy/yr
    assert 115.0 < change4_lnd.LND_SURFACE_DOSE_mGy_per_year < 116.5


def test_table1_aggregate_ts_shape_and_dtype():
    """`_table1_aggregate_ts()` must return a length-1 numpy structured array
    with a `dose_rate_total_uGy_per_hr_Si` field approximately equal to 13.2.
    """
    ts = change4_lnd._table1_aggregate_ts()
    assert len(ts) == 1
    assert "dose_rate_total_uGy_per_hr_Si" in ts.dtype.names
    assert abs(ts["dose_rate_total_uGy_per_hr_Si"][0] - 13.2) < 0.01


def test_reproduce_from_table1_aggregate():
    """Pipeline regression: Table 1 aggregate value through arithmetic gives ~116 mGy/yr.

    Passes `_table1_aggregate_ts()` into `reproduce_published_number()` and
    asserts the result is within 0.5% of `LND_SURFACE_DOSE_mGy_per_year`.
    No CSV required; tests the arithmetic path unconditionally.
    """
    ts = change4_lnd._table1_aggregate_ts()
    derived = change4_lnd.reproduce_published_number(ts=ts)
    expected = change4_lnd.LND_SURFACE_DOSE_mGy_per_year
    assert abs(derived - expected) / expected < 0.005


def test_load_dose_timeseries_raises_file_not_found_when_csv_absent():
    """`load_dose_timeseries()` with no args must raise `FileNotFoundError`
    when the CSV is absent. This is the expected behavior until the data file
    is present.
    """
    with pytest.raises(FileNotFoundError):
        change4_lnd.load_dose_timeseries()


@pytest.mark.xfail(
    reason="CSV absent until LND PI responds or CLPDS registration completes; see data/env/change4_lnd_dose_timeseries.SOURCE.md",
    strict=True,
    raises=FileNotFoundError,
)
def test_dose_timeseries_loads_non_empty():
    """`load_dose_timeseries()` must return a non-empty time series once the CSV is present."""
    ts = change4_lnd.load_dose_timeseries()
    assert ts is not None
    assert len(ts) > 0


@pytest.mark.xfail(
    reason="CSV absent; will pass once real time-series data is present",
    strict=True,
    raises=FileNotFoundError,
)
def test_reproduce_published_number_within_5pct():
    """Deriving the annual dose from raw LND time-series data must land within
    +/-5% of the published 116 mGy(Si)/yr. This is the 'show your work' test —
    without it, every downstream lambda_SEU number is suspect.
    """
    derived_mGy_per_year = change4_lnd.reproduce_published_number()
    expected = change4_lnd.LND_SURFACE_DOSE_mGy_per_year
    relative_error = abs(derived_mGy_per_year - expected) / expected
    assert relative_error < 0.05, (
        f"Derived {derived_mGy_per_year:.1f} mGy/yr differs from published "
        f"{expected:.1f} mGy/yr by {relative_error * 100:.1f}% (>5% tolerance)"
    )
