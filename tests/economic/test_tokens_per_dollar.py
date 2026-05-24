"""Tests for cosmo_regulus.economic.tokens_per_dollar -- $/M-tokens model."""

import pytest

from cosmo_regulus.economic.tokens_per_dollar import (
    DEFAULT_GPU_COST_USD,
    DEFAULT_GPU_MASS_KG,
    DEFAULT_LAUNCH_COST_USD_PER_KG,
    SECONDS_PER_YEAR,
    TokenCostModel,
)


def test_basic_construction():
    m = TokenCostModel(gpu_count=100)
    assert m.gpu_count == 100
    assert m.gpu_cost_usd == DEFAULT_GPU_COST_USD


def test_cost_per_million_tokens_is_positive():
    m = TokenCostModel(gpu_count=1000)
    cpm = m.cost_per_million_tokens()
    assert cpm > 0.0


def test_replica_factor_increases_cost_linearly():
    m1 = TokenCostModel(gpu_count=1000, replica_factor=1.0)
    m2 = TokenCostModel(gpu_count=1000, replica_factor=2.0)
    m3 = TokenCostModel(gpu_count=1000, replica_factor=3.0)
    assert m2.cost_per_million_tokens() == pytest.approx(2 * m1.cost_per_million_tokens())
    assert m3.cost_per_million_tokens() == pytest.approx(3 * m1.cost_per_million_tokens())


def test_scrub_overhead_increases_cost():
    m_clean = TokenCostModel(gpu_count=1000, scrub_overhead=0.0)
    m_overhead = TokenCostModel(gpu_count=1000, scrub_overhead=0.1)
    assert m_overhead.cost_per_million_tokens() > m_clean.cost_per_million_tokens()


def test_launch_cost_correctly_included():
    """Total hardware-line cost = (gpu_cost + gpu_mass * launch_cost) per GPU."""
    m = TokenCostModel(gpu_count=1)
    expected_total_per_year = (
        DEFAULT_GPU_COST_USD + DEFAULT_GPU_MASS_KG * DEFAULT_LAUNCH_COST_USD_PER_KG
    ) / m.design_life_years
    assert m.total_cost_per_year_usd() == pytest.approx(expected_total_per_year)


def test_invalid_gpu_count_raises():
    with pytest.raises(ValueError):
        TokenCostModel(gpu_count=0)
    with pytest.raises(ValueError):
        TokenCostModel(gpu_count=-1)


def test_invalid_scrub_overhead_raises():
    with pytest.raises(ValueError):
        TokenCostModel(gpu_count=10, scrub_overhead=-0.1)
    with pytest.raises(ValueError):
        TokenCostModel(gpu_count=10, scrub_overhead=1.0)


def test_invalid_replica_factor_raises():
    with pytest.raises(ValueError):
        TokenCostModel(gpu_count=10, replica_factor=0.5)


def test_effective_tok_per_s_matches_baseline():
    m = TokenCostModel(gpu_count=10, scrub_overhead=0.0, tok_per_s_per_gpu=500)
    assert m.effective_tokens_per_second() == pytest.approx(5000)


def test_cost_per_m_tokens_order_of_magnitude():
    """Sanity: $/M-tokens for 1000 H100s in space should be O($0.10 to $10)."""
    m = TokenCostModel(gpu_count=1000)
    cpm = m.cost_per_million_tokens()
    assert 0.01 < cpm < 100.0


def test_seconds_per_year_constant():
    assert 3.15e7 < SECONDS_PER_YEAR < 3.16e7
