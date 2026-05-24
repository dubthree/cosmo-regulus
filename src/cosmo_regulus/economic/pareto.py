"""Build the economic Pareto frontier.

Sweeps the space:
- Shielding (axis 1): 0 to 200 cm regolith
- Replica count (axis 2): 1, 2, 3
- Scrub interval (axis 3): hourly, every 6h, daily, weekly

For each cell:
1. Compute lambda_SEU from env model + shielding, at *peak SEP* (worst-case design).
2. Compute quality delivered by (replica_count, scrub_interval) at that lambda.
3. If quality >= threshold: keep. Else: keep and mark dominated.
4. Mark Pareto-optimal cells.
5. Plot frontier in (shielding_cost, $/M-tokens) space, colored by replica count.

This is the headline result. The chart goes on the first page of the README
once experiments run.

v0 quality model
----------------

Per-token corruption probability for a single replica between scrubs:

    p_flip_per_token = 1 - exp(-lambda_SEU * scrub_interval_seconds / tokens_between_scrubs)

where ``tokens_between_scrubs = tok_per_s_per_gpu * scrub_interval_seconds``,
so per-token flip rate reduces to ``lambda_SEU / tok_per_s_per_gpu``. This is
the rate of HBM upsets per token of throughput.

With N replicas under voting quorum, all replicas must independently corrupt
the same token to escape detection (first-cut model assumes independent flips
and a perfect majority vote among N):

    p_uncorrected = p_flip_per_token ** N_replicas

    quality = 1 - p_uncorrected

This is intentionally simple: it does not model bit-position correlation,
common-mode failures across replicas (a shared SEP event affects all replicas
correlated, not independently), or imperfect voting. Those are v1 concerns;
see docs/limitations.md.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from cosmo_regulus.economic.shielding_mass import regolith_berm_deployment_cost
from cosmo_regulus.economic.tokens_per_dollar import (
    DEFAULT_TOK_PER_S_PER_GPU,
    TokenCostModel,
)
from cosmo_regulus.env.seu_rate import compute_seu_rate, sep_event_multiplier

# Sweep axes (v0)
DEFAULT_SHIELDING_CM: Sequence[float] = (0, 25, 50, 75, 100, 150, 200)
DEFAULT_REPLICAS: Sequence[int] = (1, 2, 3)
DEFAULT_SCRUB_INTERVAL_HOURS: Sequence[float] = (1.0, 6.0, 24.0, 168.0)

# Berm footprint -- a planning area for one compute pod (200 m^2).
# First-cut assumption; rescales the regolith cost line.
BERM_AREA_M2: float = 200.0

# Compute facility size (GPUs per pod). First-cut planning size.
DEFAULT_GPU_COUNT: int = 1000

# Scrub overhead: each scrub takes ~1 minute of throughput downtime.
# scrub_overhead = 60 s / scrub_interval_s, capped.
SCRUB_DOWNTIME_SECONDS: float = 60.0


@dataclass(frozen=True)
class ParetoPoint:
    shielding_cm: float
    replica_count: int
    scrub_interval_hours: float
    lambda_seu_per_s: float  # peak SEP, per GPU
    quality: float
    shielding_cost_usd: float
    cost_per_M_tokens_usd: float
    is_pareto: bool = False

    def to_dict(self) -> dict:
        return {
            "shielding_cm": self.shielding_cm,
            "replica_count": self.replica_count,
            "scrub_interval_hours": self.scrub_interval_hours,
            "lambda_seu_per_s": self.lambda_seu_per_s,
            "quality": self.quality,
            "shielding_cost_usd": self.shielding_cost_usd,
            "cost_per_M_tokens_usd": self.cost_per_M_tokens_usd,
            "is_pareto": self.is_pareto,
        }


def _scrub_overhead(scrub_interval_hours: float) -> float:
    scrub_interval_seconds = scrub_interval_hours * 3600.0
    overhead = SCRUB_DOWNTIME_SECONDS / scrub_interval_seconds
    return min(overhead, 0.5)  # cap so cost model doesn't blow up


def _quality(
    lambda_seu_per_s: float,
    replica_count: int,
    scrub_interval_hours: float,
    tok_per_s_per_gpu: float = DEFAULT_TOK_PER_S_PER_GPU,
) -> tuple[float, float]:
    """Return (p_flip_per_token, quality).

    p_flip_per_token: probability a single replica corrupts a given token.
    quality:          1 - probability all `replica_count` replicas corrupt the
                      same token (i.e., voting escapes detection).
    """
    # Per-token flip probability for a single replica. Scrub interval cancels
    # out at first order because both upsets and tokens accumulate linearly with
    # time between scrubs; scrub still matters in the *cost* line (overhead).
    # A v1 model would track residual bit-error accumulation between scrubs.
    p_flip_per_token = 1.0 - math.exp(-lambda_seu_per_s / tok_per_s_per_gpu)
    p_uncorrected = p_flip_per_token**replica_count
    quality = 1.0 - p_uncorrected
    return p_flip_per_token, quality


def _is_dominated(point: ParetoPoint, others: list[ParetoPoint]) -> bool:
    """A point is dominated if some other point has <= shielding cost AND
    <= $/M-tokens AND at least one of those is strictly less.
    """
    for o in others:
        if o is point:
            continue
        if (
            o.shielding_cost_usd <= point.shielding_cost_usd
            and o.cost_per_M_tokens_usd <= point.cost_per_M_tokens_usd
            and (
                o.shielding_cost_usd < point.shielding_cost_usd
                or o.cost_per_M_tokens_usd < point.cost_per_M_tokens_usd
            )
        ):
            return True
    return False


def build_pareto(
    quality_threshold: float = 0.95,
    shielding_cm_sweep: Sequence[float] = DEFAULT_SHIELDING_CM,
    replica_sweep: Sequence[int] = DEFAULT_REPLICAS,
    scrub_interval_hours_sweep: Sequence[float] = DEFAULT_SCRUB_INTERVAL_HOURS,
    gpu_count: int = DEFAULT_GPU_COUNT,
    gpu_sku: str = "H100",
    berm_area_m2: float = BERM_AREA_M2,
) -> list[dict]:
    """Sweep the design space, return all evaluated points + Pareto markers.

    Worst-case design point: each cell is evaluated at *peak SEP-event flux*
    (sep_event_multiplier max), so a configuration that meets quality at peak
    SEP also meets it during quiet sun. See module docstring for the quality
    model.

    Returns
    -------
    list[dict]
        Every evaluated cell, with ``is_pareto`` True for cells on the frontier
        among those meeting the quality threshold. Dominated and below-quality
        cells remain in the list (with ``is_pareto = False``) for diagnostic
        plotting.
    """
    # Peak SEP multiplier (sample the function at the burst midpoint).
    peak_sep = sep_event_multiplier(15.0)

    all_points: list[ParetoPoint] = []
    for shielding_cm in shielding_cm_sweep:
        lam = compute_seu_rate(shielding_cm=shielding_cm, gpu_sku=gpu_sku, sep_multiplier=peak_sep)
        shielding_cost = regolith_berm_deployment_cost(
            thickness_cm=shielding_cm, area_m2=berm_area_m2
        )
        for replica_count in replica_sweep:
            for scrub_interval_hours in scrub_interval_hours_sweep:
                _, quality = _quality(
                    lambda_seu_per_s=lam,
                    replica_count=replica_count,
                    scrub_interval_hours=scrub_interval_hours,
                )
                cost_model = TokenCostModel(
                    gpu_count=gpu_count,
                    replica_factor=float(replica_count),
                    scrub_overhead=_scrub_overhead(scrub_interval_hours),
                )
                cpm = cost_model.cost_per_million_tokens()
                all_points.append(
                    ParetoPoint(
                        shielding_cm=float(shielding_cm),
                        replica_count=int(replica_count),
                        scrub_interval_hours=float(scrub_interval_hours),
                        lambda_seu_per_s=lam,
                        quality=quality,
                        shielding_cost_usd=shielding_cost,
                        cost_per_M_tokens_usd=cpm,
                    )
                )

    # Identify Pareto-optimal points among those meeting quality threshold.
    qualifying = [p for p in all_points if p.quality >= quality_threshold]
    marked = []
    for p in all_points:
        is_pareto = p in qualifying and not _is_dominated(p, qualifying)
        marked.append(
            ParetoPoint(
                shielding_cm=p.shielding_cm,
                replica_count=p.replica_count,
                scrub_interval_hours=p.scrub_interval_hours,
                lambda_seu_per_s=p.lambda_seu_per_s,
                quality=p.quality,
                shielding_cost_usd=p.shielding_cost_usd,
                cost_per_M_tokens_usd=p.cost_per_M_tokens_usd,
                is_pareto=is_pareto,
            )
        )

    return [p.to_dict() for p in marked]


def plot_pareto(
    frontier: list[dict],
    output_path: str | Path,
    quality_threshold: float = 0.95,
) -> None:
    """Plot shielding cost vs $/M-tokens, colored by replica count.

    Pareto-optimal points are highlighted with a large outlined marker.
    Dominated qualifying points are shown medium; below-quality points are gray.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(9, 6))

    replica_colors = {1: "#1f77b4", 2: "#2ca02c", 3: "#d62728"}

    below = [p for p in frontier if p["quality"] < quality_threshold]
    qualifying_non_pareto = [
        p for p in frontier if p["quality"] >= quality_threshold and not p["is_pareto"]
    ]
    pareto = [p for p in frontier if p["is_pareto"]]

    if below:
        ax.scatter(
            [p["shielding_cost_usd"] for p in below],
            [p["cost_per_M_tokens_usd"] for p in below],
            c="lightgray",
            s=20,
            alpha=0.5,
            label="below quality threshold",
        )

    for r, color in replica_colors.items():
        pts = [p for p in qualifying_non_pareto if p["replica_count"] == r]
        if pts:
            ax.scatter(
                [p["shielding_cost_usd"] for p in pts],
                [p["cost_per_M_tokens_usd"] for p in pts],
                c=color,
                s=40,
                alpha=0.5,
                marker="o",
                label=f"replica={r} (dominated)",
            )
        pareto_r = [p for p in pareto if p["replica_count"] == r]
        if pareto_r:
            ax.scatter(
                [p["shielding_cost_usd"] for p in pareto_r],
                [p["cost_per_M_tokens_usd"] for p in pareto_r],
                c=color,
                s=180,
                marker="*",
                edgecolors="black",
                linewidths=1.5,
                label=f"replica={r} (Pareto)",
            )

    # Draw Pareto frontier line (sorted by x)
    if pareto:
        pareto_sorted = sorted(pareto, key=lambda p: p["shielding_cost_usd"])
        ax.plot(
            [p["shielding_cost_usd"] for p in pareto_sorted],
            [p["cost_per_M_tokens_usd"] for p in pareto_sorted],
            color="black",
            linestyle="--",
            linewidth=1,
            alpha=0.6,
            label="Pareto frontier",
        )

    ax.set_xlabel("Shielding cost (USD, regolith berm deployment)")
    ax.set_ylabel("Cost per million tokens (USD)")
    ax.set_title(
        "Economic Pareto: lunar-polar GPU compute, peak-SEP worst case\n"
        "First-cut model -- environment anchored on Zhang 2020 Chang'E-4 LND "
        "aggregate;\ncross-section assumed; see docs/limitations.md",
        fontsize=10,
    )
    ax.legend(fontsize=8, loc="best")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_path, dpi=120)
    plt.close(fig)
