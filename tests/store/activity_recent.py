"""Activity at times near the real clock, for tests that run ``amoeba`` itself: it takes
no clock, and a hub deletes what has expired by the real one (slice 384).
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Final

from amoeba.store.store import Store
from store.activity_rows import (
    amoeba_answers,
    ask,
    dismiss,
    end_request,
    give,
    key_of,
    note,
    pm_answers,
    report_release,
    report_session,
    say,
    send,
)
from store.decision_support import CORE, LINT, TOOLS, seed_programs

#: One line past a page of notes: with ``seed_recent``'s other lines, two pages.
NOTES: Final = 51
MARKUP: Final = "<b>bold</b> **stars** \x1b[2J\x07"
SESSION: Final = "5" * 32


def seed_recent(store: Store, *, notes: int = NOTES) -> datetime:
    """Two programs with a member each, and lines of nearly every kind on the acting
    machine; the time of the oldest line."""
    start = datetime.now(UTC) - timedelta(hours=2)
    seed_programs(store)

    def at(minutes: float) -> datetime:
        return start + timedelta(minutes=minutes)

    with store.write() as transaction:
        send(transaction, "ask-1", CORE, LINT, at(0), subject=MARKUP)
        for number in range(notes):
            name = f"note-{number}"
            moment = at(1 + number / 100)
            note(transaction, name, CORE, moment, member=LINT, delivered=[LINT])
        end_request(transaction, "ask-1", at(2))
        ask(transaction, key_of(1), LINT, at(3))
        amoeba_answers(transaction, key_of(1), at(4))
        ask(transaction, key_of(2), CORE, at(5))
        pm_answers(transaction, key_of(2), at(6))
        ask(transaction, key_of(3), CORE, at(7))
        dismiss(transaction, key_of(3), at(8))
        give(transaction, "Prefer the smaller change", at(9), program=TOOLS)
        report_release(transaction, LINT, 1, at(10), version="v1")
        report_session(transaction, SESSION, CORE, at(11), "conversation-1")
        say(
            transaction,
            "entry-1",
            at(12),
            project=CORE,
            words=MARKUP,
            question=MARKUP,
            expires_at=at(60 * 24 * 30),
        )
    return start
