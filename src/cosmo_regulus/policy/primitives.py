"""Thin interface over detection and recovery primitives.

In v0 we implement minimal versions whose only purpose is to exercise the
adaptive scheduler. In v1 we may call into ReaLM directly when the cited
project's API permits.

Detection:
- range_guard:     activation NaN/Inf and clip-to-bound checks
- entropy_check:   output-token entropy spike detection
- weight_checksum: per-layer weight block checksum
- kv_hash:         KV cache hash on commit
- replica_vote:    multi-replica decode agreement check

Recovery:
- token_rollback:    re-decode the affected token from prior context
- weight_scrub:      reload weights from canonical store
- replica_fallback:  drop a diverged replica, continue with quorum
- warm_restart:      reload model, lose KV state

Each primitive exposes a uniform `apply(...)` interface so the adaptive
scheduler can compose policies dynamically.
"""

from __future__ import annotations
from typing import Protocol


class DetectionPrimitive(Protocol):
    """Interface every detection primitive implements."""

    name: str
    cost_throughput_pct: float  # estimated overhead
    catches_what: str  # short description

    def apply(self, *args, **kwargs):
        ...


class RecoveryPrimitive(Protocol):
    """Interface every recovery primitive implements."""

    name: str
    cost_when_triggered: str  # short description
    triggered_by: str  # which detection primitive(s)

    def apply(self, *args, **kwargs):
        ...


# TODO: implement at least one of each as a working stub for the scheduler tests
