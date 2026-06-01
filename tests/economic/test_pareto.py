"""Tests for cosmo_regulus.economic.pareto -- frontier builder + plot."""

import csv
from pathlib import Path

from cosmo_regulus.economic import pareto
from cosmo_regulus.env.seu_rate import peak_sep_multiplier, sep_event_multiplier


def test_pareto_uses_peak_sep_multiplier():
    """peak_sep_multiplier() must equal the burst-window value and exceed background."""
    assert peak_sep_multiplier() == sep_event_multiplier(15.0)
    assert peak_sep_multiplier() > 1.0


def test_build_pareto_returns_nonempty():
    pts = pareto.build_pareto(quality_threshold=0.95)
    assert len(pts) > 0


def test_build_pareto_has_at_least_one_optimal_point():
    """At quality >= 0.95, the v0 model must produce at least one Pareto point."""
    pts = pareto.build_pareto(quality_threshold=0.95)
    pareto_points = [p for p in pts if p["is_pareto"]]
    assert len(pareto_points) >= 1


def test_pareto_points_meet_quality_threshold():
    pts = pareto.build_pareto(quality_threshold=0.95)
    for p in pts:
        if p["is_pareto"]:
            assert p["quality"] >= 0.95


def test_sweep_covers_full_grid():
    """7 shielding * 3 replica * 4 scrub = 84 evaluated cells."""
    pts = pareto.build_pareto(quality_threshold=0.95)
    assert len(pts) == 7 * 3 * 4


def test_each_point_has_required_keys():
    pts = pareto.build_pareto(quality_threshold=0.95)
    required = {
        "shielding_cm",
        "replica_count",
        "scrub_interval_hours",
        "lambda_seu_per_s",
        "quality",
        "shielding_cost_usd",
        "cost_per_M_tokens_usd",
        "is_pareto",
    }
    for p in pts:
        assert required.issubset(p.keys())


def test_pareto_optimal_means_not_dominated():
    """Cross-check: no Pareto point is strictly dominated by another qualifying point."""
    pts = pareto.build_pareto(quality_threshold=0.95)
    qualifying = [p for p in pts if p["quality"] >= 0.95]
    for p in pts:
        if not p["is_pareto"]:
            continue
        for o in qualifying:
            if o is p:
                continue
            strictly_better = (
                o["shielding_cost_usd"] <= p["shielding_cost_usd"]
                and o["cost_per_M_tokens_usd"] <= p["cost_per_M_tokens_usd"]
                and (
                    o["shielding_cost_usd"] < p["shielding_cost_usd"]
                    or o["cost_per_M_tokens_usd"] < p["cost_per_M_tokens_usd"]
                )
            )
            assert not strictly_better, f"Pareto-flagged point {p} is dominated by {o}"


def test_higher_shielding_costs_more():
    """Shielding cost is monotone in thickness."""
    pts = pareto.build_pareto(quality_threshold=0.95)
    cost_by_cm = {}
    for p in pts:
        cost_by_cm[p["shielding_cm"]] = p["shielding_cost_usd"]
    sorted_cm = sorted(cost_by_cm.keys())
    sorted_costs = [cost_by_cm[c] for c in sorted_cm]
    for a, b in zip(sorted_costs, sorted_costs[1:]):
        assert b > a


def test_plot_pareto_writes_png(tmp_path: Path):
    pts = pareto.build_pareto(quality_threshold=0.95)
    out = tmp_path / "result.png"
    pareto.plot_pareto(pts, out)
    assert out.exists()
    assert out.stat().st_size > 1000  # not a trivial empty PNG


def test_plot_pareto_creates_parent_dir(tmp_path: Path):
    pts = pareto.build_pareto(quality_threshold=0.95)
    out = tmp_path / "subdir" / "result.png"
    pareto.plot_pareto(pts, out)
    assert out.exists()


def test_replica_2_50cm_meets_target_quality():
    """Sanity: the design point cited in the spec (50 cm + 2 replicas) clears 0.95."""
    pts = pareto.build_pareto(quality_threshold=0.95)
    candidates = [p for p in pts if p["shielding_cm"] == 50.0 and p["replica_count"] == 2]
    assert candidates, "expected at least one (50 cm, 2 replica) cell"
    # All four scrub-intervals at 50cm/2-replicas should clear 0.95 since
    # scrub interval does not affect quality at first order in v0.
    for p in candidates:
        assert p["quality"] >= 0.95


def test_higher_quality_threshold_keeps_fewer_pareto_points():
    pts_low = pareto.build_pareto(quality_threshold=0.95)
    pts_high = pareto.build_pareto(quality_threshold=0.999)
    n_low = sum(1 for p in pts_low if p["is_pareto"])
    n_high = sum(1 for p in pts_high if p["is_pareto"])
    # Tighter threshold cannot increase the number of Pareto-eligible points.
    assert n_high <= n_low


def test_csv_round_trip(tmp_path: Path):
    """A points.csv emitted from build_pareto should round-trip."""
    pts = pareto.build_pareto(quality_threshold=0.95)
    csv_path = tmp_path / "points.csv"
    with csv_path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(pts[0].keys()))
        writer.writeheader()
        writer.writerows(pts)
    rows = list(csv.DictReader(csv_path.open()))
    assert len(rows) == len(pts)
