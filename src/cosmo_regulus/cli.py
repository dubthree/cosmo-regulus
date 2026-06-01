"""Command-line interface.

Usage (planned):
    cosmo-regulus --version
    cosmo-regulus env validate --source change4-lnd
    cosmo-regulus pareto --site connecting-ridge --quality 0.95
    cosmo-regulus sel --site connecting-ridge --shielding-cm 100
    cosmo-regulus simulate --scheduler adaptive --duration 24h
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from cosmo_regulus import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cosmo-regulus",
        description="Adaptive radiation-tolerance scheduling and economic Pareto curve.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    sub = parser.add_subparsers(dest="command", metavar="<command>")

    # env -- environment data validation and inspection
    p_env = sub.add_parser("env", help="environment data tools")
    env_sub = p_env.add_subparsers(dest="env_command")
    env_sub.add_parser(
        "validate",
        help="reproduce published dose-rate measurements from raw inputs",
    )

    # pareto -- economic Pareto curve
    p_pareto = sub.add_parser("pareto", help="compute the economic Pareto curve")
    p_pareto.add_argument(
        "--site",
        required=True,
        help="environment site key (e.g., 'connecting-ridge', 'leo-sso')",
    )
    p_pareto.add_argument(
        "--quality",
        type=float,
        default=0.95,
        help="iso-quality threshold (default: 0.95)",
    )
    p_pareto.add_argument(
        "--output-dir",
        default="experiments/01-pareto-baseline",
        help="directory for result.png + points.csv (default: experiments/01-pareto-baseline)",
    )

    # sel -- single-event latch-up: destructive attrition + availability + $/M-tokens
    p_sel = sub.add_parser(
        "sel",
        help="single-event latch-up: destructive replacement rate, availability, $/M-tokens",
    )
    p_sel.add_argument(
        "--site",
        required=True,
        help="environment site key (e.g., 'connecting-ridge')",
    )
    p_sel.add_argument(
        "--shielding-cm",
        type=float,
        default=100.0,
        help="regolith berm thickness in cm (default: 100); SEL is weakly shielding-dependent",
    )
    p_sel.add_argument(
        "--gpu-count",
        type=int,
        default=1000,
        help="fleet size, one replica's worth of GPUs (default: 1000)",
    )
    p_sel.add_argument(
        "--gpu-sku",
        default="H100",
        help="GPU SKU label, reported only (SEL device params are placeholders) (default: H100)",
    )
    p_sel.add_argument(
        "--survivability",
        type=float,
        default=None,
        help=(
            "fraction of latch-ups recovered by mitigation (current-limit + power-cycle); "
            "0.0 = unmitigated/all destructive (default: model placeholder)"
        ),
    )
    p_sel.add_argument(
        "--peak-sep",
        action="store_true",
        help="evaluate at worst-case peak-SEP heavy-ion flux instead of quiet GCR",
    )

    # simulate -- run the adaptive scheduler against a synthetic environment timeline
    p_sim = sub.add_parser(
        "simulate",
        help="run adaptive scheduler against a synthetic environment timeline",
    )
    p_sim.add_argument(
        "--scheduler",
        choices=["adaptive", "static"],
        default="adaptive",
    )
    p_sim.add_argument(
        "--duration",
        default="24h",
        help="simulation duration (e.g., '24h', '7d')",
    )

    return parser


def _run_pareto(args: argparse.Namespace) -> int:
    # Lazy import so `cosmo-regulus --version` doesn't pay matplotlib's import cost.
    from cosmo_regulus.economic.pareto import build_pareto, plot_pareto

    if args.site != "connecting-ridge":
        print(
            f"[cosmo-regulus] warning: site={args.site!r} not in v0 site registry; "
            f"using connecting-ridge defaults",
            file=sys.stderr,
        )

    if not (0.0 < args.quality <= 1.0):
        print(
            f"[cosmo-regulus] error: --quality must be in (0, 1]; got {args.quality}",
            file=sys.stderr,
        )
        return 2

    points = build_pareto(quality_threshold=args.quality)

    if not points:
        print(
            "[cosmo-regulus] error: build_pareto returned no points; "
            "check site parameters and quality threshold",
            file=sys.stderr,
        )
        return 2

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    png_path = output_dir / "result.png"
    csv_path = output_dir / "points.csv"

    plot_pareto(points, png_path, quality_threshold=args.quality)

    fieldnames = list(points[0].keys())
    with csv_path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(points)

    pareto_points = [p for p in points if p["is_pareto"]]
    print(f"[cosmo-regulus] wrote {png_path}")
    print(f"[cosmo-regulus] wrote {csv_path}")
    print(
        f"[cosmo-regulus] {len(pareto_points)} Pareto-optimal points "
        f"(of {len(points)} evaluated) at quality >= {args.quality}:"
    )
    print()
    header = (
        f"{'shielding_cm':>13} {'replicas':>9} {'scrub_h':>9} "
        f"{'quality':>9} {'shield_$':>12} {'$/M-tok':>12}"
    )
    print(header)
    print("-" * len(header))
    for p in sorted(pareto_points, key=lambda x: x["cost_per_M_tokens_usd"]):
        print(
            f"{p['shielding_cm']:>13.0f} "
            f"{p['replica_count']:>9d} "
            f"{p['scrub_interval_hours']:>9.1f} "
            f"{p['quality']:>9.4f} "
            f"{p['shielding_cost_usd']:>12.0f} "
            f"{p['cost_per_M_tokens_usd']:>12.2f}"
        )
    return 0


def _run_sel(args: argparse.Namespace) -> int:
    from cosmo_regulus.env.sel_rate import (
        compute_sel_rate_per_year,
        default_device_params,
        destructive_sel_rate_per_year,
    )
    from cosmo_regulus.env.seu_rate import peak_sep_multiplier
    from cosmo_regulus.economic.sel_economics import sel_economics

    if args.site != "connecting-ridge":
        print(
            f"[cosmo-regulus] warning: site={args.site!r} not in v0 site registry; "
            f"using connecting-ridge defaults",
            file=sys.stderr,
        )

    if args.shielding_cm < 0:
        print(
            f"[cosmo-regulus] error: --shielding-cm must be non-negative; got {args.shielding_cm}",
            file=sys.stderr,
        )
        return 2

    if args.gpu_count <= 0:
        print(
            f"[cosmo-regulus] error: --gpu-count must be positive; got {args.gpu_count}",
            file=sys.stderr,
        )
        return 2

    device = default_device_params()
    if args.survivability is not None:
        if not (0.0 <= args.survivability <= 1.0):
            print(
                f"[cosmo-regulus] error: --survivability must be in [0, 1]; "
                f"got {args.survivability}",
                file=sys.stderr,
            )
            return 2
        device["latchup_survivability"] = args.survivability

    sep_multiplier = peak_sep_multiplier() if args.peak_sep else 1.0

    total_per_device = compute_sel_rate_per_year(
        shielding_cm=args.shielding_cm, sep_multiplier=sep_multiplier, device=device
    )
    destructive_per_device = destructive_sel_rate_per_year(
        shielding_cm=args.shielding_cm, sep_multiplier=sep_multiplier, device=device
    )
    econ = sel_economics(
        destructive_sel_per_device_per_year=destructive_per_device,
        total_sel_per_device_per_year=total_per_device,
        gpu_count=args.gpu_count,
    )

    flux_label = "peak SEP (worst case)" if args.peak_sep else "quiet GCR background"
    print(
        "[cosmo-regulus] single-event latch-up (SEL) model -- first-cut, "
        "device coefficients are PLACEHOLDERS"
    )
    print(f"  site                : {args.site}")
    print(f"  gpu_sku             : {args.gpu_sku} ({args.gpu_count} GPUs)")
    print(f"  shielding           : {args.shielding_cm:.0f} cm regolith")
    print(f"  flux                : {flux_label}")
    print(f"  LET_th              : {device['let_th_MeV_cm2_per_mg']:.1f} MeV-cm^2/mg")
    print(f"  sigma_sat           : {device['sigma_sat_cm2']:.2e} cm^2")
    print(f"  survivability       : {device['latchup_survivability']:.2f} (recovered fraction)")
    print()
    print(f"  SEL events/device/yr      : {total_per_device:.4g}")
    print(f"  destructive/device/yr     : {destructive_per_device:.4g}")
    print(f"  fleet replacements/yr     : {econ.replacements_per_year:.4g}")
    print(f"  replacement cost/yr (USD) : {econ.replacement_cost_per_year_usd:,.0f}")
    print(f"  availability              : {econ.availability:.6f}")
    print(f"  SEL $/M-tokens (additive) : {econ.sel_cost_per_M_tokens_usd:.4f}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "pareto":
        return _run_pareto(args)

    if args.command == "sel":
        return _run_sel(args)

    print(
        f"[cosmo-regulus] command '{args.command}' is not yet implemented",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
