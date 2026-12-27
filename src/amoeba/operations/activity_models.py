"""The request and result of ``activity``: what happened across every repo and machine
(slice 384, API Contracts)."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from enum import StrEnum

from pydantic import StrictStr, field_validator

from amoeba.config.user_config import NonBlank
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.set_up_models import FrozenModel
from amoeba.operations.since import parse_since
from amoeba.store.activity_position import ActivityPosition, position_from_text
from amoeba.store.vocabulary import ActivityEvent, ActivityKind


class ActivityRequest(FrozenModel):
    """Which lines: every one, or those that match each field given."""

    program: NonBlank | None = None
    #: A member's name or id; a removed one's id.
    member: NonBlank | None = None
    #: A machine's name.
    machine: NonBlank | None = None
    kind: ActivityKind | None = None
    #: The ``next`` of an earlier result, its time in the store's form once validated.
    before: StrictStr | None = None

    @field_validator("before")
    @classmethod
    def _stored_form(cls, value: str | None) -> str | None:
        if value is None:
            return None
        position = position_from_text(value)
        return replace(position, at=parse_since(position.at)).to_text()

    @property
    def position(self) -> ActivityPosition | None:
        return None if self.before is None else position_from_text(self.before)


class ActivityOutcome(StrEnum):
    LISTED = "listed"
    #: One record, in full.
    SHOWN = "shown"
    REJECTED = "rejected"


class ActivityRejection(StrEnum):
    MALFORMED = "malformed"
    UNKNOWN_PROGRAM = "unknown_program"
    UNKNOWN_MEMBER = "unknown_member"
    #: Neither registered nor named by a kept report or word.
    UNKNOWN_MACHINE = "unknown_machine"
    #: Never given, or no longer kept.
    NO_SUCH_RECORD = "no_such_record"


class LineState(StrEnum):
    """What a line says of its record where the store has no word for it. Any other
    state is the stored one: a request's, a question's, a resume's, a wake's outcome or
    a session's."""

    #: The PM took the answer back.
    RETRACTED = "retracted"
    #: No run was given the answer yet.
    NOT_HANDED_BACK = "not_handed_back"
    ACTIVE = "active"
    WITHDRAWN = "withdrawn"
    VERSIONED = "versioned"
    UNVERSIONED = "unversioned"
    RUNNING = "running"
    #: Past its deadline with no end recorded.
    OVERDUE = "overdue"


class ActivityLineView(FrozenModel):
    """One event. ``text``, ``about`` and ``detail`` are cut to 300 characters."""

    event: ActivityEvent
    kind: ActivityKind
    #: With the kind, what ``activity`` takes as ``record``: ``<kind>:<id>``.
    id: str
    #: The hub's clock.
    at: datetime
    #: Who acted, or whom the record is about.
    member: MemberName | None
    #: A message's recipient or a standing answer's member.
    to: MemberName | None
    #: A program note's program or a standing answer's.
    to_program: str | None
    #: Every program of ``member`` and ``to``, and ``to_program``; sorted.
    programs: tuple[str, ...]
    machine: str | None
    session: str | None
    text: str | None
    #: What ``text`` answers or ends.
    about: str | None
    #: Whether ``text`` or ``about`` was cut.
    text_cut: bool
    #: What has become of the record by now; null for a note and for recorded words.
    state: str | None
    #: Why, when the state has a reason.
    detail: str | None


class ActivityResult(FrozenModel):
    """Lines, newest first. Fields that do not apply are null or empty."""

    outcome: ActivityOutcome
    rejection: ActivityRejection | None = None
    problems: tuple[str, ...] = ()
    #: What the texts shown are: other agents' words, the user's, or both.
    notice: str | None = None
    lines: tuple[ActivityLineView, ...] = ()
    #: What to give as ``before`` to go on; null only when nothing older is left to
    #: look at, so a result with few lines or none can have one.
    next: str | None = None
