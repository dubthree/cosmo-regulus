"""Command-line interface.

Usage (planned):
    cosmo-regulus --version
    cosmo-regulus env validate --source change4-lnd
    cosmo-regulus pareto --site connecting-ridge --quality 0.95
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


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "pareto":
        return _run_pareto(args)

    print(
        f"[cosmo-regulus] command '{args.command}' is not yet implemented",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
