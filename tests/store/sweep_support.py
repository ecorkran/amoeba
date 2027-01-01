"""The times the sweeps go by in the tests."""

from __future__ import annotations

from typing import Final

from amoeba.store.sweep_times import SweepTimes
from store.user_message_support import STALE_SECONDS

TIMES: Final = SweepTimes(
    stale_seconds=STALE_SECONDS, silent_seconds=3600, open_days=7, keep_days=90
)
