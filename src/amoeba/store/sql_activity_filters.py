"""The clauses that narrow the activity list by member, program and machine (slice 384,
D3).

Each reads the row ``r`` of its source. Every ``?`` of a clause takes the one value its
filter has.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Final

from amoeba.store.vocabulary import DeliveryEvent, StandingReach


def is_one_of(*columns: str) -> str:
    """Whether one of the columns is the parameter."""
    return f"({' OR '.join(f'{column} = ?' for column in columns)})"


def in_program(*columns: str) -> str:
    """Whether a member one of the columns names is in the program; a removed member
    counts by the memberships it kept."""
    held = " OR ".join(
        "EXISTS (SELECT 1 FROM memberships AS held "
        f"WHERE held.member_id = {column} AND held.program_id = ?)"
        for column in columns
    )
    return f"({held})"


#: A member the note ``r`` was delivered to.
_TOLD: Final = (
    f"told.message_id = r.message_id AND told.event = '{DeliveryEvent.SENT.value}'"
)
NOTE_MEMBER: Final = (
    f"({is_one_of('r.from_member', 'r.to_member')} OR EXISTS "
    f"(SELECT 1 FROM deliveries AS told WHERE {_TOLD} AND told.member_id = ?))"
)
NOTE_PROGRAM: Final = (
    f"(r.to_program = ? OR {in_program('r.from_member', 'r.to_member')} OR EXISTS "
    "(SELECT 1 FROM deliveries AS told CROSS JOIN memberships AS held "
    f"ON held.member_id = told.member_id AND held.program_id = ? WHERE {_TOLD}))"
)
#: A standing answer belongs to whom it reaches now, a withdrawn one too.
_REACHES_ALL: Final = f"r.reach = '{StandingReach.ALL.value}'"
STANDING_MEMBER: Final = (
    f"({_REACHES_ALL} OR r.member_id = ? OR EXISTS (SELECT 1 FROM memberships AS held "
    "WHERE held.member_id = ? AND held.program_id = r.program_id))"
)
STANDING_PROGRAM: Final = (
    f"({_REACHES_ALL} OR r.program_id = ? OR {in_program('r.member_id')})"
)

#: A wake keeps its machine's id, which goes when the machine is removed.
WAKE_MACHINE: Final = "r.machine_id = (SELECT machine_id FROM machines WHERE name = ?)"


class UnreadClause(StrEnum):
    """Whether the PM has not marked the row read: its number is above the marker ``?``
    of its sort (D4; 320 D6)."""

    ANSWER = "r.seq > ?"
    #: A case with no number was never decided, and is not unread.
    CASE = "r.decision_no > ?"
