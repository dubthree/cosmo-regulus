"""Build the economic Pareto frontier.

Sweeps the space:
- Shielding (axis 1): 0 to 200 cm regolith, or 0 to 100 g/cm^2 Al
- Replica count (axis 2): 1, 2, 3, 4
- Scrub interval (axis 3): never, hourly, daily, weekly

For each cell:
1. Compute lambda_SEU from env model + shielding.
2. Compute quality delivered by (replica_count, scrub_interval) at that lambda.
3. If quality >= threshold: compute $/M-tokens. Else: discard.
4. Plot the Pareto-optimal frontier in (shielding_cost, $/M-tokens) space,
   with iso-quality contours.

This is the headline result. The chart goes on the first page of the README
once experiments run.

TODO:
- build_pareto(env, gpu_sku, quality_threshold, axis_ranges) -> ParetoFrontier
- plot_pareto(frontier, output_path) -> matplotlib figure
"""

from __future__ import annotations


def build_pareto(*args, **kwargs):
    raise NotImplementedError("TODO")


def plot_pareto(frontier, output_path: str) -> None:
    raise NotImplementedError("TODO")
