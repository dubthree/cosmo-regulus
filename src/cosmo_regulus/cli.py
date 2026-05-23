"""Command-line interface.

Usage (planned):
    cosmo-regulus --version
    cosmo-regulus env validate --source change4-lnd
    cosmo-regulus pareto --site connecting-ridge --quality 0.95
    cosmo-regulus simulate --scheduler adaptive --duration 24h
"""

from __future__ import annotations

import argparse
import sys

from cosmo_regulus import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cosmo-regulus",
        description="Adaptive radiation-tolerance scheduling and economic Pareto curve.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    sub = parser.add_subparsers(dest="command", metavar="<command>")

    # env — environment data validation and inspection
    p_env = sub.add_parser("env", help="environment data tools")
    env_sub = p_env.add_subparsers(dest="env_command")
    env_sub.add_parser(
        "validate",
        help="reproduce published dose-rate measurements from raw inputs",
    )

    # pareto — economic Pareto curve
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

    # simulate — run the adaptive scheduler against a synthetic environment timeline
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


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    # All commands currently stubbed out; the scaffold proves the wiring.
    print(
        f"[cosmo-regulus] command '{args.command}' is not yet implemented",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
