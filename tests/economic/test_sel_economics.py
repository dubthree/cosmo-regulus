"""Tests for cosmo_regulus.economic.sel_economics -- SEL-driven attrition economics."""

import pytest

from cosmo_regulus.economic import sel_economics


def test_replacement_count_scales_with_destructive_rate_and_fleet():
    r = sel_economics.sel_economics(
        destructive_sel_per_device_per_year=0.1,
        total_sel_per_device_per_year=0.1,
        gpu_count=1000,
    )
    assert r.replacements_per_year == pytest.approx(100.0)
    assert r.replacement_cost_per_year_usd > 0.0


def test_zero_sel_is_free_and_fully_available():
    """No latch-ups -> no replacement cost, no downtime, no SEL $/M-tokens line."""
    r = sel_economics.sel_economics(
        destructive_sel_per_device_per_year=0.0,
        total_sel_per_device_per_year=0.0,
        gpu_count=1000,
    )
    assert r.replacements_per_year == 0.0
    assert r.replacement_cost_per_year_usd == 0.0
    assert r.availability == 1.0
    assert r.sel_cost_per_M_tokens_usd == 0.0


def test_more_destructive_sel_lowers_availability():
    low = sel_economics.sel_economics(
        destructive_sel_per_device_per_year=0.01,
        total_sel_per_device_per_year=0.01,
        gpu_count=1000,
    )
    high = sel_economics.sel_economics(
        destructive_sel_per_device_per_year=0.1,
        total_sel_per_device_per_year=0.1,
        gpu_count=1000,
    )
    assert high.availability < low.availability
    assert high.sel_cost_per_M_tokens_usd > low.sel_cost_per_M_tokens_usd


def test_recovered_latchups_cost_less_than_destructive():
    """Same total SEL: a fleet where most latch-ups are recovered has higher
    availability and lower replacement cost than one where all are destructive."""
    all_destructive = sel_economics.sel_economics(
        destructive_sel_per_device_per_year=0.1,
        total_sel_per_device_per_year=0.1,
        gpu_count=1000,
    )
    mostly_recovered = sel_economics.sel_economics(
        destructive_sel_per_device_per_year=0.01,
        total_sel_per_device_per_year=0.1,
        gpu_count=1000,
    )
    assert mostly_recovered.availability > all_destructive.availability
    assert (
        mostly_recovered.replacement_cost_per_year_usd
        < all_destructive.replacement_cost_per_year_usd
    )


def test_availability_floor_is_independent_of_replicas():
    """SEL availability is per-device and does not improve by adding replicas.

    The economics function has no replica knob: voting cannot resurrect a burned-out
    GPU. This test documents that contract by confirming availability depends only on
    the per-device rate, not fleet size.
    """
    small = sel_economics.sel_economics(
        destructive_sel_per_device_per_year=0.05,
        total_sel_per_device_per_year=0.05,
        gpu_count=100,
    )
    large = sel_economics.sel_economics(
        destructive_sel_per_device_per_year=0.05,
        total_sel_per_device_per_year=0.05,
        gpu_count=10000,
    )
    assert small.availability == pytest.approx(large.availability)


def test_total_below_destructive_raises():
    with pytest.raises(ValueError):
        sel_economics.sel_economics(
            destructive_sel_per_device_per_year=0.1,
            total_sel_per_device_per_year=0.05,
            gpu_count=1000,
        )


def test_nonpositive_gpu_count_raises():
    with pytest.raises(ValueError):
        sel_economics.sel_economics(
            destructive_sel_per_device_per_year=0.1,
            total_sel_per_device_per_year=0.1,
            gpu_count=0,
        )


def test_fleet_wipeout_gives_infinite_cost():
    """If per-device destructive rate is high enough to exhaust the year, availability
    floors at 0 and the SEL $/M-tokens is infinite (no tokens delivered)."""
    r = sel_economics.sel_economics(
        destructive_sel_per_device_per_year=100.0,
        total_sel_per_device_per_year=100.0,
        gpu_count=1000,
    )
    assert r.availability == 0.0
    assert r.sel_cost_per_M_tokens_usd == float("inf")
