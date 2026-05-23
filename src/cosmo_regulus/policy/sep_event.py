"""Solar Energetic Particle (SEP) event detection and burst-mode escalation.

A single SEP event can boost the particle flux by 10^4 to 10^5 times the
GCR baseline for hours to days. If the adaptive scheduler does not escalate
quickly enough, output quality collapses.

Event-mode behavior:
- Detection: incoming particle-flux signal exceeds threshold (e.g., 100x
  rolling baseline for >= 5 minutes).
- Escalation: scheduler switches to all-replicas-voting + most-frequent-scrub.
- De-escalation: when flux returns to within 2x baseline for >= 15 minutes,
  step back down to nominal policy.

TODO:
- detect_event(flux_timeseries) -> bool
- escalation_policy(): the policy to enter on event detection
- deescalation_check(): when it's safe to step back down
"""

from __future__ import annotations

EVENT_DETECTION_THRESHOLD_MULTIPLE: float = 100.0  # x rolling baseline
EVENT_DETECTION_DURATION_minutes: int = 5
DEESCALATION_FLUX_MULTIPLE: float = 2.0
DEESCALATION_DURATION_minutes: int = 15


def detect_event(flux_timeseries) -> bool:
    """True if the recent flux time series indicates an SEP event in progress."""
    raise NotImplementedError("TODO")
