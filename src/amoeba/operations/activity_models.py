"""The request and result of ``activity``: what happened across every repo and machine
(slice 384, API Contracts)."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from enum import StrEnum
from typing import Final, Literal, Self

from pydantic import StrictStr, field_validator, model_validator

from amoeba.config.user_config import NonBlank
from amoeba.operations.case_models import CaseView
from amoeba.operations.decisions_models import DecisionsRecord, MemberName
from amoeba.operations.list_registry import StandingRow
from amoeba.operations.message_results import NoteView, RequestView
from amoeba.operations.report_release_models import ReleaseReport
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.session_models import SessionReportLine
from amoeba.operations.set_up_models import FrozenModel
from amoeba.operations.since import parse_since
from amoeba.operations.user_message_models import UserMessageView
from amoeba.store.activity_position import (
    ActivityKey,
    ActivityPosition,
    position_from_text,
    record_from_text,
)
from amoeba.store.answer_values import DeclineReason
from amoeba.store.vocabulary import (
    ActivityEvent,
    ActivityKind,
    ClosedReason,
    QuestionState,
    WakeOutcome,
)

#: The kinds that ``unread`` lists.
UNREAD_KINDS: Final = (
    ActivityKind.AMOEBA_ANSWER,
    ActivityKind.PM_ANSWER,
    ActivityKind.CASE,
)


class ActivityRequest(FrozenModel):
    """Which lines: every one, or those that match each field given."""

    program: NonBlank | None = None
    #: A member's name or id; a removed one's id.
    member: NonBlank | None = None
    #: A machine's name.
    machine: NonBlank | None = None
    kind: ActivityKind | None = None
    #: Only the answers and the decided cases above the PM's markers; absent means
    #: every line.
    unread: Literal[True] | None = None
    #: The ``next`` of an earlier result, its time in the store's form once validated.
    before: StrictStr | None = None
    #: One record instead of lines, ``<kind>:<id>``; not with any other field.
    record: StrictStr | None = None

    @field_validator("before")
    @classmethod
    def _stored_form(cls, value: str | None) -> str | None:
        if value is None:
            return None
        position = position_from_text(value)
        return replace(position, at=parse_since(position.at)).to_text()

    @field_validator("record")
    @classmethod
    def _names_a_record(cls, value: str | None) -> str | None:
        if value is not None:
            record_from_text(value)
        return value

    @model_validator(mode="after")
    def _record_is_alone(self) -> Self:
        others = [
            name
            for name in type(self).model_fields
            if name != "record" and getattr(self, name) is not None
        ]
        if self.record is not None and others:
            raise ValueError(f"record is not given with {', '.join(others)}")
        return self

    @model_validator(mode="after")
    def _unread_is_of_what_is_marked_read(self) -> Self:
        if self.unread is None:
            return self
        if self.kind is not None and self.kind not in UNREAD_KINDS:
            raise ValueError(
                f"unread takes the kind {' or '.join(UNREAD_KINDS)}, not {self.kind}"
            )
        if self.machine is not None:
            raise ValueError("unread takes no machine: an answer is of none")
        return self

    @property
    def is_all_unread(self) -> bool:
        """Whether it starts at the newest unread line and leaves none out: then
        marking them read passes none the caller was not told of (D4)."""
        return self.unread is not None and all(
            value is None
            for value in (self.program, self.member, self.kind, self.before)
        )

    @property
    def position(self) -> ActivityPosition | None:
        return None if self.before is None else position_from_text(self.before)

    @property
    def record_key(self) -> tuple[ActivityKind, ActivityKey] | None:
        """The kind and key ``record`` names."""
        return None if self.record is None else record_from_text(self.record)


class ActivityOutcome(StrEnum):
    LISTED = "listed"
    #: One record, in full.
    SHOWN = "shown"
    REJECTED = "rejected"


class ActivityRejection(StrEnum):
    MALFORMED = "malformed"
    UNKNOWN_PROGRAM = "unknown_program"
    UNKNOWN_MEMBER = "unknown_member"
    #: Neither registered nor named by a kept report, word, message or case.
    UNKNOWN_MACHINE = "unknown_machine"
    #: Never given, or no longer kept.
    NO_SUCH_RECORD = "no_such_record"


class LineState(StrEnum):
    """What a line says of its record where the store has no word for it. Any other
    state is the stored one: a request's, a question's, a resume's, a wake's outcome, a
    session's, a message's or a case's."""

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


class ActivityQuestion(FrozenModel):
    """A question a run asked, whoever answered it."""

    run_id: str
    paused_at: str
    slice_label: str | None
    question: str
    state: QuestionState
    #: Why Amoeba did not answer it; null when it did, or has not finished.
    waiting_reason: DeclineReason | None
    waiting_detail: str | None
    closed_reason: ClosedReason | None
    closed_detail: str | None
    closed_at: datetime | None
    #: When Amoeba took it up; for one held on a request, when it last did.
    asked_at: datetime
    #: The request it waits on, or waited on.
    request_id: str | None
    #: Its answers, oldest first, each as ``record`` takes it.
    answers: tuple[str, ...]


class ActivityWake(FrozenModel):
    """A run of a member's wake command. The command is ``status``'s to show."""

    #: Null for a wake from before directories were kept.
    directory: str | None
    started_at: datetime
    deadline_at: datetime
    ended_at: datetime | None
    outcome: WakeOutcome | None
    exit_code: int | None
    detail: str | None


#: Which field of ``ActivityRecord`` holds a kind's view.
VIEW_OF_KIND: Final[dict[ActivityKind, str]] = {
    ActivityKind.REQUEST: "request",
    ActivityKind.NOTE: "note",
    ActivityKind.QUESTION: "question",
    ActivityKind.AMOEBA_ANSWER: "answer",
    ActivityKind.PM_ANSWER: "answer",
    ActivityKind.STANDING: "standing",
    ActivityKind.RELEASE: "release",
    ActivityKind.WAKE: "wake",
    ActivityKind.REPORT: "report",
    ActivityKind.SAID: "said",
    ActivityKind.MESSAGE: "message",
    ActivityKind.CASE: "case",
}


class ActivityRecord(FrozenModel):
    """One record in full. Exactly one view is set, the one of its kind."""

    kind: ActivityKind
    id: str
    #: These three as the record's line has them.
    member: MemberName | None
    machine: str | None
    session: str | None
    request: RequestView | None = None
    note: NoteView | None = None
    answer: DecisionsRecord | None = None
    standing: StandingRow | None = None
    release: ReleaseReport | None = None
    said: SaidRecordView | None = None
    report: SessionReportLine | None = None
    question: ActivityQuestion | None = None
    wake: ActivityWake | None = None
    message: UserMessageView | None = None
    case: CaseView | None = None

    @model_validator(mode="after")
    def _has_the_view_of_its_kind(self) -> Self:
        given = {
            name for name in VIEW_OF_KIND.values() if getattr(self, name) is not None
        }
        if given != {VIEW_OF_KIND[self.kind]}:
            raise ValueError(f"a {self.kind} was given the views {sorted(given)}")
        return self


class ActivityResult(FrozenModel):
    """Lines, newest first, or one record. What does not apply is null or empty."""

    outcome: ActivityOutcome
    rejection: ActivityRejection | None = None
    problems: tuple[str, ...] = ()
    #: What the texts shown are: other agents' words, the user's, or both.
    notice: str | None = None
    lines: tuple[ActivityLineView, ...] = ()
    #: What to give as ``before`` to go on; null only when nothing older is left to
    #: look at, so a result with few lines or none can have one.
    next: str | None = None
    #: The PM's marker for answers when read; this and the four below only with
    #: ``unread``.
    marker: int | None = None
    #: The PM's marker for cases when read.
    cases_marker: int | None = None
    #: How many answers and cases are unread, over every page and whatever else is asked
    #: for.
    unread_count: int | None = None
    #: The highest unread answer's number, which ``mark_read`` may safely be given.
    #: Null with none, with another filter or with ``before``.
    read_through: int | None = None
    #: The same for the cases: the highest ``decision_no``, for ``cases_through``.
    cases_read_through: int | None = None
    #: Set only when ``shown``.
    record: ActivityRecord | None = None
