"""Smoke tests: verify the package installs and basic imports work."""

import cosmo_regulus


def test_version_present():
    assert cosmo_regulus.__version__
    assert isinstance(cosmo_regulus.__version__, str)


def test_submodules_importable():
    from cosmo_regulus import env, policy, economic, cli  # noqa: F401


def test_cli_parser_builds():
    from cosmo_regulus.cli import build_parser

    parser = build_parser()
    assert parser.prog == "cosmo-regulus"


def test_published_anchor_numbers_are_sane():
    """Sanity check on hardcoded published values in env stubs."""
    from cosmo_regulus.env.change4_lnd import (
        LND_SURFACE_DOSE_mGy_per_year,
        LND_SURFACE_DOSE_RATE_uGy_per_hr,
    )
    from cosmo_regulus.env.crater import CRATER_LUNAR_ORBIT_DOSE_mGy_per_year

    # Chang'E-4 LND published value: ~116 mGy/yr; allow +/- 5% tolerance
    assert 110 < LND_SURFACE_DOSE_mGy_per_year < 122
    assert LND_SURFACE_DOSE_RATE_uGy_per_hr == 13.2

    # CRaTER orbital value should agree with LND surface within ~15%
    ratio = CRATER_LUNAR_ORBIT_DOSE_mGy_per_year / LND_SURFACE_DOSE_mGy_per_year
    assert 0.85 < ratio < 1.20
