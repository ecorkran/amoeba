"""The times that the store's sweeps go by, from the config (slice 325)."""

from __future__ import annotations

from amoeba.config.user_config import UserConfig
from amoeba.store.sweep_times import SweepTimes


def sweep_times(config: UserConfig) -> SweepTimes:
    """What ``sweep``, ``sweep_due`` and ``sweep_cases`` are told of the config."""
    return SweepTimes(
        stale_seconds=config.session_stale_seconds,
        silent_seconds=config.session_silent_seconds,
        open_days=config.case_open_days,
        keep_days=config.case_keep_days,
    )
