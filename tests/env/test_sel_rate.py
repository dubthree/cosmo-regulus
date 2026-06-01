"""Tests for cosmo_regulus.env.sel_rate -- single-event latch-up (SEL) model."""

import pytest

from cosmo_regulus.env import sel_rate
from cosmo_regulus.env import shielding


def test_sel_rate_positive_at_background():
    """Per-device SEL rate at quiet GCR should be positive and modest (events/yr)."""
    r = sel_rate.compute_sel_rate_per_year(shielding_cm=100.0)
    assert r > 0.0
    # Order-of-magnitude: a fraction-of-one to a few destructive latch-ups per
    # device-year at the placeholder coefficients.
    assert 1e-3 < r < 1e2


def test_no_events_below_threshold():
    """Weibull cross-section is exactly zero at or below LET_th (hard threshold)."""
    let_th = sel_rate.DEFAULT_LET_TH_MeV_cm2_per_mg
    assert sel_rate.weibull_cross_section(let_th) == 0.0
    assert sel_rate.weibull_cross_section(let_th - 1.0) == 0.0
    assert sel_rate.weibull_cross_section(0.0) == 0.0
    # Above threshold it is strictly positive.
    assert sel_rate.weibull_cross_section(let_th + 5.0) > 0.0


def test_weibull_saturates_toward_sigma_sat():
    """Cross-section rises monotonically toward sigma_sat and never exceeds it."""
    sigma_sat = sel_rate.DEFAULT_SIGMA_SAT_cm2
    let_th = sel_rate.DEFAULT_LET_TH_MeV_cm2_per_mg
    near = sel_rate.weibull_cross_section(let_th + 10.0)
    mid = sel_rate.weibull_cross_section(let_th + 50.0)
    far = sel_rate.weibull_cross_section(let_th + 1e3)
    assert near < mid <= far <= sigma_sat
    assert far == pytest.approx(sigma_sat, rel=1e-3)


def test_higher_threshold_gives_fewer_events():
    """A device with a higher LET_th sees a harder/sparser part of the spectrum.

    Raising LET_th cuts the integrated heavy-ion flux above threshold (steep power
    law), so the SEL rate falls.
    """
    soft = sel_rate.default_device_params()
    soft["let_th_MeV_cm2_per_mg"] = 5.0
    hard = sel_rate.default_device_params()
    hard["let_th_MeV_cm2_per_mg"] = 40.0
    r_soft = sel_rate.compute_sel_rate_per_year(shielding_cm=100.0, device=soft)
    r_hard = sel_rate.compute_sel_rate_per_year(shielding_cm=100.0, device=hard)
    assert r_hard < r_soft


def test_smaller_sigma_sat_gives_proportionally_fewer_events():
    """SEL rate scales with sigma_sat (a smaller-cross-section device latches less)."""
    big = sel_rate.default_device_params()
    big["sigma_sat_cm2"] = 1e-3
    small = sel_rate.default_device_params()
    small["sigma_sat_cm2"] = 1e-5
    r_big = sel_rate.compute_sel_rate_per_year(shielding_cm=100.0, device=big)
    r_small = sel_rate.compute_sel_rate_per_year(shielding_cm=100.0, device=small)
    assert r_small < r_big
    # Cross-section is linear in sigma_sat at fixed LET, so the rate ratio tracks it.
    assert r_small / r_big == pytest.approx(1e-2, rel=1e-6)


def test_sep_hardening_increases_rate():
    """A worst-case SEP heavy-ion enhancement scales the SEL rate up proportionally."""
    r_bg = sel_rate.compute_sel_rate_per_year(shielding_cm=100.0, sep_multiplier=1.0)
    r_sep = sel_rate.compute_sel_rate_per_year(shielding_cm=100.0, sep_multiplier=1e4)
    assert r_sep > r_bg
    assert r_sep / r_bg == pytest.approx(1e4, rel=1e-6)


def test_shielding_has_limited_effect_on_sel():
    """Contrast with SEU: thick regolith barely reduces high-LET SEL.

    Going from 0 to 200 cm of regolith should change the SEL rate by less than a
    factor of 2 (high-LET ions penetrate), whereas the SEU rate over the same range
    drops by more than an order of magnitude.
    """
    r0 = sel_rate.compute_sel_rate_per_year(shielding_cm=0.0)
    r200 = sel_rate.compute_sel_rate_per_year(shielding_cm=200.0)
    assert r200 < r0  # some effect
    assert r200 / r0 > 0.5  # but limited: less than a 2x reduction

    # SEU over the same range collapses far more (sanity contrast).
    from cosmo_regulus.env.seu_rate import compute_seu_rate

    seu0 = compute_seu_rate(shielding_cm=0.0)
    seu200 = compute_seu_rate(shielding_cm=200.0)
    assert seu200 / seu0 < 0.1  # more than 10x reduction


def test_sel_shielding_never_below_floor():
    """No amount of regolith drives high-LET transmission below the modeled floor."""
    flux_thick = sel_rate.heavy_ion_integral_flux(
        let_cut_MeV_cm2_per_mg=sel_rate.DEFAULT_LET_TH_MeV_cm2_per_mg,
        shielding_cm=1e6,
    )
    flux_bare = sel_rate.heavy_ion_integral_flux(
        let_cut_MeV_cm2_per_mg=sel_rate.DEFAULT_LET_TH_MeV_cm2_per_mg,
        shielding_cm=0.0,
    )
    # Asymptotic transmitted fraction is SEL_SHIELDING_FLOOR of the bare flux.
    assert flux_thick / flux_bare == pytest.approx(sel_rate.SEL_SHIELDING_FLOOR, rel=1e-6)


def test_destructive_rate_respects_survivability():
    """Survivability fraction reduces the destructive (permanent) rate; total is fixed."""
    unmitigated = sel_rate.default_device_params()
    unmitigated["latchup_survivability"] = 0.0
    mitigated = sel_rate.default_device_params()
    mitigated["latchup_survivability"] = 0.9

    total = sel_rate.compute_sel_rate_per_year(shielding_cm=100.0, device=unmitigated)
    dest_unmit = sel_rate.destructive_sel_rate_per_year(shielding_cm=100.0, device=unmitigated)
    dest_mit = sel_rate.destructive_sel_rate_per_year(shielding_cm=100.0, device=mitigated)

    # Unmitigated: every latch-up is destructive.
    assert dest_unmit == pytest.approx(total, rel=1e-9)
    # Mitigation recovers 90%, so destructive drops to 10%.
    assert dest_mit == pytest.approx(0.1 * total, rel=1e-9)


def test_invalid_survivability_raises():
    bad = sel_rate.default_device_params()
    bad["latchup_survivability"] = 1.5
    with pytest.raises(ValueError):
        sel_rate.destructive_sel_rate_per_year(shielding_cm=100.0, device=bad)


def test_heavy_ion_flux_rejects_nonpositive_let_cut():
    with pytest.raises(ValueError):
        sel_rate.heavy_ion_integral_flux(let_cut_MeV_cm2_per_mg=0.0, shielding_cm=0.0)


def test_sel_uses_same_environment_anchor():
    """SEL flux scales with the same measured LND surface-dose anchor as SEU."""
    from cosmo_regulus.env.change4_lnd import LND_SURFACE_DOSE_mGy_per_year

    # Reference flux is a fixed factor of the measured annual surface dose.
    assert sel_rate.HEAVY_ION_REF_FLUX_per_cm2_per_s == pytest.approx(
        LND_SURFACE_DOSE_mGy_per_year * 5.0e-5, rel=1e-9
    )
    # And the regolith attenuation reuses the env shielding module.
    assert shielding.regolith_attenuation(0.0) == 1.0
