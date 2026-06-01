"""Single-Event Latch-up (SEL) rate model: heavy-ion LET spectrum -> per-device SEL events/yr.

This is a *different failure mode* from the SEU model in :mod:`cosmo_regulus.env.seu_rate`.
SEU (soft error) flips a stored bit and is recoverable in software (ECC, weight
scrubbing, replica voting). SEL is a parasitic latch-up triggered by a heavy ion
depositing charge above a device LET threshold. An unmitigated latch-up draws a
sustained high current through a parasitic thyristor structure and can permanently
destroy an unscreened commercial part. SEL therefore drives *hardware replacement
rate* (permanent attrition) and an availability floor, not a soft-error budget.

Two facts make SEL economically distinct from SEU and are the reason this module
exists:

1. SEL is NOT mitigated by ECC, scrubbing, or replicas. Voting three corrupted-but-
   alive GPUs does nothing about a fourth GPU that latched up and burned out.
2. A thick regolith berm does NOT stop the high-LET heavy ions that cause SEL.
   The galactic-cosmic-ray (GCR) iron-group tail that dominates the integrated LET
   spectrum above ~15 MeV-cm^2/mg is highly penetrating; adding regolith mostly
   produces secondary fragments and barely moves the high-LET integral flux. This
   is the opposite of the SEU channel, where the bulk proton flux attenuates
   roughly exponentially with areal density.

Physics
-------

Per-device SEL rate is the convolution of the heavy-ion LET spectrum at the device
with the device SEL cross-section response::

    R_SEL [events/s] = INT_{LET_th}^{inf}  phi(LET) * sigma_SEL(LET)  d(LET)

where:
- ``phi(LET)`` is the differential heavy-ion flux (ions/cm^2/s per unit LET) behind
  a given shielding depth, derived from the same measured environment anchor as the
  SEU side (Chang'E-4 LND surface dose, Zhang et al. 2020), with a worst-case SEP
  option consistent with how the SEU side handles peak SEP.
- ``sigma_SEL(LET)`` is the device SEL cross-section, a Weibull response with a
  threshold ``LET_th`` (no latch-up below it) saturating at ``sigma_sat``.

v0 model (first-cut, scalar-integral)
-------------------------------------

We collapse the differential integral to a single evaluation against the
*integrated* heavy-ion flux above threshold, consistent with the scalar style of
the SEU module. The heavy-ion integral flux above a LET cut is modeled as a power
law in the LET cut (the GCR iron-group spectrum falls off steeply with LET), so a
device with a higher ``LET_th`` sees exponentially fewer ions:

    phi_HI(>LET_cut) = phi_HI_ref * (LET_cut / LET_ref) ** (-SPECTRUM_INDEX)

The effective SEL cross-section seen by that integrated flux is the saturating
Weibull evaluated a fixed margin above threshold (representative-LET evaluation):

    sigma_SEL(LET) = 0                                              if LET <= LET_th
                   = sigma_sat * (1 - exp(-((LET - LET_th)/W) ** s)) if LET >  LET_th

The per-device rate is then ``phi_HI(>LET_th) * sigma_SEL_eff``, and we convert to
events/yr. This is a deliberate simplification (the proper calculation integrates
phi(LET) * sigma(LET) over LET); it preserves the two qualitative behaviors that
matter for planning: a hard threshold (no events below LET_th) and a saturating
response, while keeping the same honest first-cut posture as the SEU side.

Every device coefficient below (LET_th, sigma_sat, the Weibull width/exponent, and
the latch-up survivability fraction) is an explicit PLACEHOLDER pending vendor data
sheets or a heavy-ion beam test (LBNL / TAMU). Commercial GPUs are not SEL-screened
and no public SEL cross-section for an H100/B200-class part exists; the values here
are order-of-magnitude stand-ins chosen so the model produces plausible attrition
numbers, NOT measured device parameters. This is a planning model, not flight
certification.

A v1 model should integrate a real differential LET spectrum (CREME96 / Nymmik GCR
plus a measured SEP heavy-ion spectrum) against a beam-tested sigma_SEL(LET) curve.
See docs/limitations.md.
"""

from __future__ import annotations

import math
from typing import TypedDict

from cosmo_regulus.env import shielding
from cosmo_regulus.env.change4_lnd import LND_SURFACE_DOSE_mGy_per_year

# --- Environment: heavy-ion integral flux above a LET cut ---------------------

# Reference integrated heavy-ion flux above LET_ref at the unshielded lunar surface,
# in ions/cm^2/s. First-cut PLACEHOLDER. Order of magnitude from the GCR iron-group
# integral flux at solar minimum (a few x 1e-3 ions/cm^2/s above ~1 MeV-cm^2/mg is a
# common CREME96/Nymmik planning figure); we tie it loosely to the measured LND dose
# anchor so it tracks the same environment. Pending CREME96 / beam-derived spectra.
HEAVY_ION_REF_FLUX_per_cm2_per_s: float = (
    LND_SURFACE_DOSE_mGy_per_year * 5.0e-5
)  # ~= 5.8e-3 ions/cm^2/s above LET_ref

# LET at which HEAVY_ION_REF_FLUX is quoted (MeV-cm^2/mg). First-cut PLACEHOLDER.
LET_REF_MeV_cm2_per_mg: float = 1.0

# Power-law index of the integral heavy-ion flux vs LET cut: phi(>LET) ~ LET^-index.
# First-cut PLACEHOLDER. The GCR LET spectrum falls steeply through the iron peak;
# an index of ~2 is an order-of-magnitude stand-in for the integral roll-off.
SPECTRUM_INDEX: float = 2.0

# Fraction of the high-LET heavy-ion integral flux that survives a regolith berm.
# UNLIKE the SEU channel, shielding barely helps against SEL: the high-LET GCR tail
# is highly penetrating and shielding adds secondary fragments. We model only a weak
# attenuation, floored well above zero, so that thick berms cannot drive SEL to zero.
# First-cut PLACEHOLDER. ``SEL_SHIELDING_FLOOR`` is the asymptotic transmitted
# fraction no amount of regolith can beat for the high-LET channel.
SEL_SHIELDING_FLOOR: float = 0.7
# How much of the (1 - floor) headroom the ordinary GCR attenuation curve removes.
SEL_SHIELDING_WEIGHT: float = 0.3

# --- Device: SEL cross-section (Weibull) --------------------------------------
# ALL of the following are explicit PLACEHOLDERS pending vendor / beam-test data.
# Commercial GPUs (H100, B200) are not SEL-screened and publish no SEL cross-section.

# Threshold LET below which no latch-up occurs (MeV-cm^2/mg). PLACEHOLDER.
# Hardened parts sit at >37; soft commercial CMOS can latch as low as ~3-8.
DEFAULT_LET_TH_MeV_cm2_per_mg: float = 8.0

# Saturation SEL cross-section per device (cm^2). PLACEHOLDER. A whole-die latch-up
# cross-section for a large CMOS part is often quoted in the 1e-3 to 1e-1 cm^2 range.
DEFAULT_SIGMA_SAT_cm2: float = 1.0e-3

# Weibull width (MeV-cm^2/mg) and dimensionless shape exponent. PLACEHOLDERS.
DEFAULT_WEIBULL_WIDTH_MeV_cm2_per_mg: float = 20.0
DEFAULT_WEIBULL_EXPONENT: float = 2.0

# LET margin above threshold at which the representative cross-section is evaluated
# (MeV-cm^2/mg). First-cut PLACEHOLDER for the scalar-integral collapse.
SEL_EVAL_MARGIN_MeV_cm2_per_mg: float = 10.0

# Fraction of latch-ups that are RECOVERED (non-destructive) when on-board mitigation
# (current-limit detection + fast power-cycle) is assumed present. The complement is
# destructive (permanent part loss). 0.0 = no mitigation, every SEL is destructive;
# a screened/mitigated design pushes this toward 1.0. First-cut PLACEHOLDER and a
# modeled parameter: unmitigated SEL is destructive, mitigation can recover some of it.
DEFAULT_LATCHUP_SURVIVABILITY: float = 0.0

SECONDS_PER_YEAR: float = 365.25 * 24.0 * 3600.0


class SELDeviceParams(TypedDict):
    let_th_MeV_cm2_per_mg: float
    sigma_sat_cm2: float
    weibull_width_MeV_cm2_per_mg: float
    weibull_exponent: float
    latchup_survivability: float


def default_device_params() -> SELDeviceParams:
    """Return the first-cut PLACEHOLDER SEL device parameters.

    None of these are measured values for any real GPU; see module docstring.
    """
    return SELDeviceParams(
        let_th_MeV_cm2_per_mg=DEFAULT_LET_TH_MeV_cm2_per_mg,
        sigma_sat_cm2=DEFAULT_SIGMA_SAT_cm2,
        weibull_width_MeV_cm2_per_mg=DEFAULT_WEIBULL_WIDTH_MeV_cm2_per_mg,
        weibull_exponent=DEFAULT_WEIBULL_EXPONENT,
        latchup_survivability=DEFAULT_LATCHUP_SURVIVABILITY,
    )


def weibull_cross_section(
    let_MeV_cm2_per_mg: float,
    let_th_MeV_cm2_per_mg: float = DEFAULT_LET_TH_MeV_cm2_per_mg,
    sigma_sat_cm2: float = DEFAULT_SIGMA_SAT_cm2,
    weibull_width_MeV_cm2_per_mg: float = DEFAULT_WEIBULL_WIDTH_MeV_cm2_per_mg,
    weibull_exponent: float = DEFAULT_WEIBULL_EXPONENT,
) -> float:
    """Device SEL cross-section (cm^2) at a given LET via a saturating Weibull.

    Returns exactly 0.0 at or below ``LET_th`` (hard threshold: no latch-up below
    the device threshold), rising toward ``sigma_sat`` as LET increases. This is the
    standard single-event Weibull form used to fit beam-test cross-section curves.
    """
    if let_MeV_cm2_per_mg <= let_th_MeV_cm2_per_mg:
        return 0.0
    x = (let_MeV_cm2_per_mg - let_th_MeV_cm2_per_mg) / weibull_width_MeV_cm2_per_mg
    return sigma_sat_cm2 * (1.0 - math.exp(-(x**weibull_exponent)))


def heavy_ion_integral_flux(
    let_cut_MeV_cm2_per_mg: float,
    shielding_cm: float,
    sep_multiplier: float = 1.0,
) -> float:
    """Integrated heavy-ion flux above ``let_cut`` behind ``shielding_cm`` of regolith.

    Power-law roll-off in the LET cut (steeper cut -> far fewer ions), then a *weak*
    shielding attenuation: the high-LET GCR tail is penetrating, so transmission is
    floored at ``SEL_SHIELDING_FLOOR`` and only the headroom above the floor follows
    the ordinary GCR attenuation curve. ``sep_multiplier`` scales the flux for a
    worst-case SEP heavy-ion enhancement, mirroring the SEU side.

    Returns ions/cm^2/s.
    """
    if let_cut_MeV_cm2_per_mg <= 0:
        raise ValueError(f"let_cut must be positive, got {let_cut_MeV_cm2_per_mg}")
    ratio = let_cut_MeV_cm2_per_mg / LET_REF_MeV_cm2_per_mg
    surface_flux = HEAVY_ION_REF_FLUX_per_cm2_per_s * ratio ** (-SPECTRUM_INDEX)

    gcr_transmitted = shielding.regolith_attenuation(shielding_cm)
    sel_transmitted = SEL_SHIELDING_FLOOR + SEL_SHIELDING_WEIGHT * gcr_transmitted

    return surface_flux * sel_transmitted * sep_multiplier


def compute_sel_rate_per_year(
    shielding_cm: float,
    sep_multiplier: float = 1.0,
    device: SELDeviceParams | None = None,
) -> float:
    """Per-device SEL events per year (all latch-ups, destructive or not).

    First-cut scalar-integral collapse: integrated heavy-ion flux above the device
    ``LET_th`` times the Weibull cross-section evaluated a fixed margin above
    threshold. See module docstring for the simplification and the placeholder
    posture of every device coefficient.

    Parameters
    ----------
    shielding_cm
        Regolith berm thickness in cm. Note: shielding has limited effect on SEL
        (high-LET ions penetrate), unlike its strong effect on SEU.
    sep_multiplier
        Worst-case SEP heavy-ion enhancement (1.0 = quiet GCR background). Use
        ``peak_sep_multiplier()`` from the SEU module for the worst-case design point.
    device
        SEL device parameters; defaults to the placeholder set.

    Returns
    -------
    float
        Expected SEL events per device per year.
    """
    d = device if device is not None else default_device_params()
    let_th = d["let_th_MeV_cm2_per_mg"]

    flux_above_th = heavy_ion_integral_flux(
        let_cut_MeV_cm2_per_mg=let_th,
        shielding_cm=shielding_cm,
        sep_multiplier=sep_multiplier,
    )
    sigma_eff = weibull_cross_section(
        let_MeV_cm2_per_mg=let_th + SEL_EVAL_MARGIN_MeV_cm2_per_mg,
        let_th_MeV_cm2_per_mg=let_th,
        sigma_sat_cm2=d["sigma_sat_cm2"],
        weibull_width_MeV_cm2_per_mg=d["weibull_width_MeV_cm2_per_mg"],
        weibull_exponent=d["weibull_exponent"],
    )
    rate_per_s = flux_above_th * sigma_eff
    return rate_per_s * SECONDS_PER_YEAR


def destructive_sel_rate_per_year(
    shielding_cm: float,
    sep_multiplier: float = 1.0,
    device: SELDeviceParams | None = None,
) -> float:
    """Per-device *destructive* (permanent) SEL events per year.

    Applies the modeled latch-up survivability: a fraction
    ``latchup_survivability`` of latch-ups are caught by on-board mitigation
    (current-limit detection + fast power-cycle) and recovered; the complement is
    destructive (permanent part loss). With the default survivability of 0.0, every
    SEL is destructive (the unmitigated, worst-case commercial-part assumption).
    """
    d = device if device is not None else default_device_params()
    survivability = d["latchup_survivability"]
    if not 0.0 <= survivability <= 1.0:
        raise ValueError(f"latchup_survivability must be in [0, 1], got {survivability}")
    total = compute_sel_rate_per_year(
        shielding_cm=shielding_cm, sep_multiplier=sep_multiplier, device=device
    )
    return total * (1.0 - survivability)
