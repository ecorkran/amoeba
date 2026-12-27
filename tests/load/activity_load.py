"""The activity's part of the door load case (slice 384, 12.2): a store whose sources
are longer than one reply looks through, the reads made of it, and the machine that
makes the dearest of them through the door.

The read narrowed by a member with no rows is the dearest: no index of a source's time
holds its member, so it looks through as many rows as a reply may and finds none.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any, Final

from hub_fixture import SECOND, FixtureHub
from store.activity_rows import amoeba_answers, ask, key_of
from store.decision_support import CORE, TRADING, at
from store.seed import insert_member

from amoeba.store.answers import record_resume
from amoeba.store.store import Store
from amoeba.store.vocabulary import ResumeOutcome
from load.door_load_support import SEEDED_ANSWERS, client_of, timed

#: How many answers the store holds, each to a question of its own.
STORED_ANSWERS: Final = 20_000
#: Those beside ``seed_answers``'.
OLD_ANSWERS: Final = STORED_ANSWERS - SEEDED_ANSWERS
#: Before 2020, from when the load's ``decisions`` readers read.
OLD_START: Final = datetime(2019, 1, 1, tzinfo=UTC)
#: A member with a name and no row in any source.
QUIET_MEMBER: Final = "load-quiet-member"
ACTIVITY_PERIOD_SECONDS: Final = 1.0
UNREAD_DOCUMENT: Final[dict[str, object]] = {"unread": True}
QUIET_DOCUMENT: Final[dict[str, object]] = {"member": QUIET_MEMBER}


def seed_old_answers(store: Store) -> None:
    """``OLD_ANSWERS`` answers of Amoeba's, their questions and ``QUIET_MEMBER``. Seeded
    after ``seed_answers``, so marking its last one read leaves these unread; each has
    reached its run, so no resume waits (as ``seed_resumed``)."""
    with store.write() as transaction:
        insert_member(
            transaction,
            project_id=QUIET_MEMBER,
            program_id=TRADING,
            rules_paths=(),
            authorize_allow=(),
            authorize_deny=(),
            registered_at=at(0),
            updated_at=at(0),
            name=QUIET_MEMBER,
        )
        for number in range(OLD_ANSWERS):
            moment = OLD_START + timedelta(minutes=number)
            key = ask(transaction, key_of(f"old-{number}"), CORE, moment)
            assert record_resume(
                transaction,
                amoeba_answers(transaction, key, moment),
                ResumeOutcome.RESUMED,
                detail=None,
                log=None,
                at=moment,
                claim_id=None,
            )


def check_unread(shown: dict[str, Any]) -> None:
    """Every old answer was counted as unread."""
    assert shown["outcome"] == "listed", shown
    assert shown["unread_count"] >= OLD_ANSWERS, shown["unread_count"]


def check_quiet(shown: dict[str, Any]) -> None:
    """The reply stopped at the most rows it may look through: there is more to read."""
    assert shown["outcome"] == "listed", shown
    assert shown["next"] is not None, shown


def quiet_reader_body(hub: FixtureHub, stop_at: float) -> Callable[[], list[float]]:
    """One machine reading a quiet member's activity through the door, every
    ``ACTIVITY_PERIOD_SECONDS`` until ``stop_at``."""

    def reading() -> list[float]:
        client, cert = client_of(hub, SECOND)
        times: list[float] = []
        due = time.monotonic()
        while time.monotonic() < stop_at:
            took, shown = timed(
                client, cert, "activity", QUIET_DOCUMENT, think_seconds=0
            )
            check_quiet(shown)
            times.append(took)
            due += ACTIVITY_PERIOD_SECONDS
            time.sleep(max(0.0, due - time.monotonic()))
        return times

    return reading
