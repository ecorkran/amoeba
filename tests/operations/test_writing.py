"""When a session sees what is written to it: the rule and the order it looks in (slice
324, D4)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

import pytest

from amoeba.operations.user_message_models import Writing
from amoeba.operations.writing import writing_to

HUB = 14
CONFIRMED = datetime(2026, 11, 10, tzinfo=UTC)


@dataclass(frozen=True)
class _Session:
    door_version: int
    push_confirmed_at: datetime | None


@pytest.mark.parametrize(
    ("session", "expected"),
    [
        (None, Writing.ENDED),
        (_Session(HUB - 1, CONFIRMED), Writing.BEHIND),
        (_Session(HUB + 1, None), Writing.BEHIND),
        (_Session(HUB, CONFIRMED), Writing.TOLD_AT_ONCE),
        (_Session(HUB, None), Writing.WHEN_IT_CHECKS),
    ],
)
def test_how_a_session_is_reached(session: _Session | None, expected: Writing) -> None:
    assert writing_to(session, HUB) is expected
