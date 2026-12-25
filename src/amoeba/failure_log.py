"""One log line for a run of the same failure (slice 263, D4), for what is tried again
every few seconds: a session's tick, its after-step, and the after-step of ``amoeba
view`` (383 D8)."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class FailureLog:
    """One WARNING when a run of failures starts or its error type changes, one INFO
    when the next attempt succeeds (263 D4): a refused call repeated every poll
    interval is one line, not one per tick."""

    def __init__(self, what: str) -> None:
        self._what = what
        self._failing: str | None = None

    def failed(self, error: Exception) -> None:
        kind = type(error).__name__
        if kind != self._failing:
            logger.warning("%s failed: %s: %s", self._what, kind, error)
        self._failing = kind

    def recovered(self) -> None:
        if self._failing is not None:
            logger.info("%s recovered", self._what)
        self._failing = None
