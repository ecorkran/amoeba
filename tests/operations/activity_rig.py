"""What the tests of ``activity`` seed and call (slice 384)."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from store.activity_world import READ_AT, build_world
from store.user_message_support import STALE_SECONDS
from store_open import open_local_store

from amoeba.operations.activity import activity
from amoeba.operations.activity_models import (
    ActivityLineView,
    ActivityOutcome,
    ActivityRejection,
    ActivityResult,
)
from amoeba.store.store import Store
from amoeba.store.vocabulary import ActivityEvent


@contextmanager
def empty_store(root: Path) -> Generator[Store]:
    with open_local_store(root / "amoeba.sqlite3") as opened:
        yield opened


@contextmanager
def world_store(root: Path) -> Generator[Store]:
    with empty_store(root) as opened:
        build_world(opened)
        yield opened


def ask_activity(
    store: Store, now: datetime = READ_AT, /, **document: object
) -> ActivityResult:
    return activity(store, document, lambda: now, stale_seconds=STALE_SECONDS)


def listed(
    store: Store, now: datetime = READ_AT, /, **document: object
) -> ActivityResult:
    result = ask_activity(store, now, **document)
    assert result.outcome is ActivityOutcome.LISTED, result.problems
    return result


def ids(result: ActivityResult) -> list[str]:
    return [line.id for line in result.lines]


def the_line(
    store: Store, event: ActivityEvent, now: datetime = READ_AT
) -> ActivityLineView:
    """The one line of the event."""
    (line,) = [line for line in listed(store, now).lines if line.event is event]
    return line


def assert_rejected(
    result: ActivityResult, rejection: ActivityRejection, *said: str
) -> None:
    assert result.outcome is ActivityOutcome.REJECTED
    assert result.rejection is rejection
    assert result.lines == ()
    assert result.next is None
    for words in said:
        assert any(words in problem for problem in result.problems), result.problems
