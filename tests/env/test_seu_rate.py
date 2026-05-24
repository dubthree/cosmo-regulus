"""Tests for cosmo_regulus.env.seu_rate -- per-GPU lambda_SEU model."""

import pytest

from cosmo_regulus.env import seu_rate


def test_compute_seu_rate_positive_at_zero_shielding_background():
    """Background GCR rate per H100 should be positive and small."""
    lam = seu_rate.compute_seu_rate(shielding_cm=0.0, sep_multiplier=1.0)
    assert lam > 0.0
    # Order-of-magnitude: 10^-3 to 10^0 upsets/s for H100 HBM at lunar surface
    assert 1e-4 < lam < 1.0


def test_shielding_reduces_rate():
    """More shielding -> lower upset rate, monotonically."""
    rates = [
        seu_rate.compute_seu_rate(shielding_cm=cm, sep_multiplier=1.0)
        for cm in (0, 25, 50, 100, 200)
    ]
    for a, b in zip(rates, rates[1:]):
        assert b < a


def test_sep_event_multiplier_scales_linearly():
    """A 10000x SEP multiplier should scale the rate by ~10000x."""
    lam_bg = seu_rate.compute_seu_rate(shielding_cm=50.0, sep_multiplier=1.0)
    lam_sep = seu_rate.compute_seu_rate(shielding_cm=50.0, sep_multiplier=1e4)
    assert lam_sep / lam_bg == pytest.approx(1e4, rel=1e-6)


def test_unknown_sku_raises():
    with pytest.raises(KeyError):
        seu_rate.compute_seu_rate(shielding_cm=50.0, gpu_sku="UNKNOWN")


def test_b200_higher_rate_than_h100():
    """B200 has more HBM than H100 -> higher SEU rate at fixed environment."""
    lam_h = seu_rate.compute_seu_rate(shielding_cm=50.0, gpu_sku="H100")
    lam_b = seu_rate.compute_seu_rate(shielding_cm=50.0, gpu_sku="B200")
    assert lam_b > lam_h


def test_sep_event_multiplier_baseline():
    """Outside the burst window the multiplier is exactly 1.0."""
    assert seu_rate.sep_event_multiplier(0.0) == 1.0
    assert seu_rate.sep_event_multiplier(11.99) == 1.0
    assert seu_rate.sep_event_multiplier(18.0) == 1.0
    assert seu_rate.sep_event_multiplier(100.0) == 1.0


def test_sep_event_multiplier_peak():
    """Inside the burst window the multiplier is 1e4."""
    assert seu_rate.sep_event_multiplier(12.0) == 1e4
    assert seu_rate.sep_event_multiplier(15.0) == 1e4
    assert seu_rate.sep_event_multiplier(17.99) == 1e4
