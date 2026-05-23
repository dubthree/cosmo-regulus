"""The adaptive scheduler -- contribution #2.

Reads a lambda_SEU estimate (from env.seu_rate, plus a live or simulated
particle-flux signal) and dials tolerance primitives in real time:

- Replica count
- Scrub interval
- Detection threshold tightness
- Voting quorum

Quiet sun: lean policy (single replica, lazy scrub).
SEP event mode: aggressive policy (multi-replica vote, frequent scrub).
Transitions: hysteresis-banded to avoid flapping.

The controller is the novel contribution. Primitives are interchangeable.

TODO:
- AdaptiveScheduler class with .update(lambda_seu) and .current_policy()
- Hysteresis bands for state transitions
- Logging hooks for the experiments runner
"""

from __future__ import annotations
from dataclasses import dataclass


@dataclass
class TolerancePolicy:
    """The output of the scheduler at a given tick."""

    replica_count: int
    scrub_interval_seconds: float
    detection_threshold: float
    voting_quorum: int


class AdaptiveScheduler:
    """Reads lambda_SEU estimates, emits TolerancePolicy."""

    def __init__(self):
        raise NotImplementedError("TODO: initialize with default quiet-sun policy")

    def update(self, lambda_seu_per_s: float) -> TolerancePolicy:
        """Called on each scheduler tick (e.g., every minute of simulated time)."""
        raise NotImplementedError("TODO: implement the controller logic")

    def current_policy(self) -> TolerancePolicy:
        raise NotImplementedError("TODO")
