"""The request and result of ``activity``: what happened across every repo and machine
(slice 384, API Contracts)."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from enum import StrEnum
from typing import Final, Literal, Self

from pydantic import StrictStr, field_validator, model_validator

from amoeba.config.user_config import NonBlank
from amoeba.operations.decisions_models import MemberName
from amoeba.operations.set_up_models import FrozenModel
from amoeba.operations.since import parse_since
from amoeba.store.activity_position import ActivityPosition, position_from_text
from amoeba.store.vocabulary import ActivityEvent, ActivityKind

#: The kinds that ``unread`` lists.
ANSWER_KINDS: Final = (ActivityKind.AMOEBA_ANSWER, ActivityKind.PM_ANSWER)


class ActivityRequest(FrozenModel):
    """Which lines: every one, or those that match each field given."""

    program: NonBlank | None = None
    #: A member's name or id; a removed one's id.
    member: NonBlank | None = None
    #: A machine's name.
    machine: NonBlank | None = None
    kind: ActivityKind | None = None
    #: Only the answers above the PM's marker; absent means every line.
    unread: Literal[True] | None = None
    #: The ``next`` of an earlier result, its time in the store's form once validated.
    before: StrictStr | None = None

    @field_validator("before")
    @classmethod
    def _stored_form(cls, value: str | None) -> str | None:
        if value is None:
            return None
        position = position_from_text(value)
        return replace(position, at=parse_since(position.at)).to_text()

    @model_validator(mode="after")
    def _unread_is_of_answers(self) -> Self:
        if self.unread is None:
            return self
        if self.kind is not None and self.kind not in ANSWER_KINDS:
            raise ValueError(
                f"unread takes the kind {' or '.join(ANSWER_KINDS)}, not {self.kind}"
            )
        if self.machine is not None:
            raise ValueError("unread takes no machine: no answer is of one")
        return self

    @property
    def is_all_unread(self) -> bool:
        """Whether it starts at the newest unread answer and leaves none out: then
        marking them read passes none the caller was not told of (D4)."""
        return self.unread is not None and all(
            value is None
            for value in (self.program, self.member, self.kind, self.before)
        )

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
    #: The PM's marker when read; this and the two below only with ``unread``.
    marker: int | None = None
    #: How many answers are unread, over every page and whatever else is asked for.
    unread_count: int | None = None
    #: The highest unread answer's number, which ``mark_read`` may safely be given.
    #: Null with none, with another filter or with ``before``.
    read_through: int | None = None
