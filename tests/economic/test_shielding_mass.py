"""Tests for cosmo_regulus.economic.shielding_mass -- kg-of-shielding -> cost."""

import pytest

from cosmo_regulus.economic import shielding_mass


def test_zero_thickness_costs_zero_regolith():
    assert shielding_mass.regolith_berm_deployment_cost(0.0, 200.0) == 0.0


def test_zero_area_costs_zero_regolith():
    assert shielding_mass.regolith_berm_deployment_cost(50.0, 0.0) == 0.0


def test_regolith_planning_number_matches_docstring():
    """200 m^2 x 50 cm = 100 m^3 = $1000 at $10/m^3."""
    cost = shielding_mass.regolith_berm_deployment_cost(thickness_cm=50.0, area_m2=200.0)
    assert cost == pytest.approx(1000.0)


def test_regolith_cost_linear_in_thickness():
    a = shielding_mass.regolith_berm_deployment_cost(25.0, 200.0)
    b = shielding_mass.regolith_berm_deployment_cost(50.0, 200.0)
    assert b == pytest.approx(2 * a)


def test_zero_aluminum_mass_costs_zero():
    assert shielding_mass.aluminum_shielding_cost(0.0, 200.0) == 0.0


def test_aluminum_cost_uses_launch_rate():
    """5 g/cm^2 * 1 m^2 = 5 g/cm^2 * 10^4 cm^2 = 50000 g = 50 kg -> $150,000."""
    cost = shielding_mass.aluminum_shielding_cost(mass_g_per_cm2=5.0, area_m2=1.0)
    assert cost == pytest.approx(150_000.0)


def test_negative_inputs_raise():
    with pytest.raises(ValueError):
        shielding_mass.regolith_berm_deployment_cost(-1.0, 200.0)
    with pytest.raises(ValueError):
        shielding_mass.regolith_berm_deployment_cost(50.0, -1.0)
    with pytest.raises(ValueError):
        shielding_mass.aluminum_shielding_cost(-1.0, 200.0)
    with pytest.raises(ValueError):
        shielding_mass.aluminum_shielding_cost(5.0, -1.0)
