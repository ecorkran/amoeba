"""When a session sees what the user writes to it now (386, D8; 324, D4): the one rule,
for a session's own page and for a case that it asked. Pure."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol

from amoeba.operations.status_machines import differs_from_hub
from amoeba.operations.user_message_models import Writing


class ReachableSession(Protocol):
    """What of a live session, stored or listed, says how it is reached."""

    @property
    def door_version(self) -> int: ...
    @property
    def push_confirmed_at(self) -> datetime | None: ...


def writing_to(session: ReachableSession | None, hub_door_version: int) -> Writing:
    """``session`` is a live one, or ``None`` when none is running."""
    if session is None:
        return Writing.ENDED
    # Before push: the hub refuses its calls, so it is told of a message and never
    # gets to read it.
    if differs_from_hub(session.door_version, hub_door_version):
        return Writing.BEHIND
    if session.push_confirmed_at is None:
        return Writing.WHEN_IT_CHECKS
    return Writing.TOLD_AT_ONCE
