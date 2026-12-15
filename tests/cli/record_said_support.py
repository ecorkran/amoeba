"""What the ``record-said`` tests share (slice 271): a config, a transcript that is
read as the child reads it, a clock that does not wait, and the records and log."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any

from cf_fixtures import DEFAULT_WORKTREE, fake_cf_run
from user_configs import example_config_text

from amoeba.cli.day_log import recent_lines
from amoeba.cli.record_said_command import SAID_LOG_NAME, Waiting
from amoeba.config.home import config_path, state_layout
from amoeba.operations.local_store import open_state_store
from amoeba.store.said import SaidRecord, said_of_session

SESSION = "3f2a9c1e-0000-4000-8000-000000000001"
MARKER = "XQZMARKERXQZ"
CF = fake_cf_run(DEFAULT_WORKTREE)


def write_config() -> None:
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(example_config_text(), encoding="utf-8")


@dataclass
class FakeClock:
    """Time that moves only when the child sleeps. ``on_sleep`` runs at each sleep."""

    now: datetime = field(default_factory=lambda: datetime.now(UTC))
    slept: float = 0.0
    on_sleep: list[Any] = field(default_factory=lambda: list[Any]())

    def waiting(self, wait_seconds: float = 1.0) -> Waiting:
        def sleep(seconds: float) -> None:
            self.slept += seconds
            self.now += timedelta(seconds=seconds)
            if self.on_sleep:
                self.on_sleep.pop(0)()

        return Waiting(
            wait_seconds=wait_seconds,
            clock=lambda: self.now,
            monotonic=lambda: self.slept,
            sleep=sleep,
        )


def records(session: str = SESSION) -> list[SaidRecord]:
    """The session's records in the local store, oldest first."""
    with open_state_store(state_layout()) as store, store.read() as transaction:
        found = said_of_session(transaction, session, datetime.now(UTC), 100)
    return found[::-1]


def failures() -> list[dict[str, Any]]:
    """The ``said`` log's lines of the last hour."""
    return recent_lines(SAID_LOG_NAME, datetime.now(UTC) - timedelta(hours=1))
