"""Tests for cosmo_regulus.env.shielding -- mass-attenuation curves."""

import math

import pytest

from cosmo_regulus.env import shielding


def test_zero_thickness_transmits_everything_regolith():
    """regolith_attenuation(0) must return exactly 1.0 (no shielding, full transmission)."""
    assert shielding.regolith_attenuation(0) == 1.0


def test_zero_thickness_transmits_everything_aluminum():
    """aluminum_attenuation(0) must return exactly 1.0."""
    assert shielding.aluminum_attenuation(0) == 1.0


def test_attenuation_is_strictly_decreasing_regolith():
    """More shielding always transmits less."""
    prev = 1.0
    for cm in [1, 10, 25, 50, 100, 200]:
        a = shielding.regolith_attenuation(cm)
        assert 0.0 < a < prev
        prev = a


def test_attenuation_is_strictly_decreasing_aluminum():
    prev = 1.0
    for gpcm2 in [1, 10, 25, 50, 100, 200]:
        a = shielding.aluminum_attenuation(gpcm2)
        assert 0.0 < a < prev
        prev = a


def test_large_shielding_approaches_zero():
    """Very thick shielding must yield very small (but positive) transmission."""
    assert shielding.regolith_attenuation(1000) < 1e-10
    assert shielding.regolith_attenuation(1000) > 0.0
    assert shielding.aluminum_attenuation(1000) < 1e-5
    assert shielding.aluminum_attenuation(1000) > 0.0


def test_exponential_form_regolith():
    """Confirm the exp(-mu * rho * t) form matches the stated coefficient."""
    cm, rho = 50.0, shielding.REGOLITH_DENSITY_g_per_cm3
    expected = math.exp(-shielding.GCR_MASS_ATTENUATION_cm2_per_g * cm * rho)
    assert shielding.regolith_attenuation(cm) == pytest.approx(expected)


def test_negative_thickness_raises():
    with pytest.raises(ValueError):
        shielding.regolith_attenuation(-1.0)
    with pytest.raises(ValueError):
        shielding.aluminum_attenuation(-1.0)


def test_zero_density_raises():
    with pytest.raises(ValueError):
        shielding.regolith_attenuation(10.0, density_g_per_cm3=0.0)
