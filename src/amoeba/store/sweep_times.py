"""The times of the config that the sweeps go by (slice 325).

The store reads no config: ``operations.sweep_times`` makes this value from it.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SweepTimes:
    """How long things stay as they are."""

    #: A session that has not beaten for this long is not live.
    stale_seconds: float
    #: What a machine or a session reported longer ago than this is not news.
    silent_seconds: float
    #: How long a case waits for the user.
    open_days: int
    #: How long a case is kept after it opened.
    keep_days: int
