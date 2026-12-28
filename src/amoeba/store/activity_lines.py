"""One line of the activity list, as its source's row gives it (slice 384, D1, D5).

Names, programs, the cut of a text and what a line's state is called are the
operation's; a line here holds what they are worked out from.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Final

from amoeba.store.activity_position import ActivityKey, ActivityPosition
from amoeba.store.answer_values import DeclineReason
from amoeba.store.cases import CaseStatus, status_from
from amoeba.store.row_values import (
    decode_timestamp,
    integer,
    optional_integer,
    optional_text,
    optional_timestamp,
    text,
    vocabulary,
)
from amoeba.store.sql_activity import Source
from amoeba.store.vocabulary import (
    KIND_OF_EVENT,
    ActivityEvent,
    ActivityKind,
    ClosedReason,
    QuestionState,
    RequestState,
    ResumeOutcome,
    SessionState,
    UserMessageState,
    WakeOutcome,
)


@dataclass(frozen=True)
class RequestFacts:
    state: RequestState
    expires_at: datetime


@dataclass(frozen=True)
class QuestionFacts:
    state: QuestionState
    #: Why Amoeba did not answer it, or for a closing line why it was closed.
    reason: DeclineReason | ClosedReason | None


@dataclass(frozen=True)
class AnswerFacts:
    retracted: bool
    retract_reason: str | None
    resume_outcome: ResumeOutcome | None
    resume_detail: str | None


@dataclass(frozen=True)
class StandingFacts:
    withdrawn: bool
    withdraw_reason: str | None


@dataclass(frozen=True)
class ReleaseFacts:
    version: str | None


@dataclass(frozen=True)
class WakeFacts:
    outcome: WakeOutcome | None
    deadline_at: datetime
    exit_code: int | None
    detail: str | None


@dataclass(frozen=True)
class ReportFacts:
    state: SessionState


@dataclass(frozen=True)
class MessageFacts:
    """What the state of a message of the user's is worked out from (386 D4)."""

    state: UserMessageState
    reason: str | None
    expires_at: datetime
    session_live: bool


@dataclass(frozen=True)
class CaseFacts:
    """What ``store.cases.status_at`` works out a case's state from (320 D4)."""

    stored: CaseStatus
    judge_by: datetime | None
    closes_at: datetime


type LineFacts = (
    RequestFacts
    | QuestionFacts
    | AnswerFacts
    | StandingFacts
    | ReleaseFacts
    | WakeFacts
    | ReportFacts
    | MessageFacts
    | CaseFacts
    | None
)


@dataclass(frozen=True)
class RecordPlace:
    """Whose a record is and where it was made, as its line has them."""

    member_id: str | None
    machine: str | None
    session_id: str | None


@dataclass(frozen=True)
class ActivityLine:
    """One event. Its texts are read to one character past the cut."""

    position: ActivityPosition
    #: Who acted, or whom the record is about; ``None`` for a standing answer.
    member_id: str | None
    #: A message's recipient or a standing answer's member.
    to_member_id: str | None
    #: A program note's program or a standing answer's.
    program_id: str | None
    machine: str | None
    session_id: str | None
    text: str | None
    about: str | None
    #: What the state is worked out from; ``None`` for a kind with no state.
    facts: LineFacts

    @property
    def event(self) -> ActivityEvent:
        return self.position.event

    @property
    def kind(self) -> ActivityKind:
        return KIND_OF_EVENT[self.position.event]


#: How many columns every source selects between its key and its facts.
_SHARED_COLUMNS: Final = 7


def position_from_row(source: Source, row: tuple[object, ...]) -> ActivityPosition:
    """The place of a row that starts with the source's time and key."""
    return ActivityPosition(
        at=text(row[0], source.time),
        event=source.event,
        key=_key(source, row[1 : 1 + len(source.keys)]),
    )


def line_from_row(source: Source, row: tuple[object, ...]) -> ActivityLine:
    """The line of a row of ``sql_activity.rows_statement``."""
    shared_from = 1 + len(source.keys)
    facts_from = shared_from + _SHARED_COLUMNS
    member, to_member, program, machine, session, body, about = _shared(
        source, row[shared_from:facts_from]
    )
    return ActivityLine(
        position=position_from_row(source, row),
        member_id=member,
        to_member_id=to_member,
        program_id=program,
        machine=machine,
        session_id=session,
        text=body,
        about=about,
        facts=_facts(source.event, row[facts_from:]),
    )


def place_from_row(source: Source, row: tuple[object, ...]) -> RecordPlace:
    """The place of a row of ``sql_activity.place_statement``."""
    member, _to_member, _program, machine, session, _text, _about = _shared(source, row)
    return RecordPlace(member_id=member, machine=machine, session_id=session)


def _shared(source: Source, values: tuple[object, ...]) -> tuple[str | None, ...]:
    return tuple(
        optional_text(value, f"{source.event} column {column}")
        for column, value in enumerate(values)
    )


def _key(source: Source, values: tuple[object, ...]) -> ActivityKey:
    match values:
        case (int() as number,):
            return number
        case (name,):
            return text(name, source.keys[0])
        case (run_id, paused_at):
            return (text(run_id, source.keys[0]), text(paused_at, source.keys[1]))
        case _:
            raise AssertionError(f"{source.event} has a key of {len(values)} columns")


def _facts(event: ActivityEvent, row: tuple[object, ...]) -> LineFacts:
    match KIND_OF_EVENT[event]:
        case ActivityKind.REQUEST:
            return RequestFacts(
                state=vocabulary(row[0], RequestState, "messages.state"),
                expires_at=decode_timestamp(row[1], "messages.expires_at"),
            )
        case ActivityKind.QUESTION:
            return QuestionFacts(
                state=vocabulary(row[0], QuestionState, "questions.state"),
                reason=_question_reason(event, row[1]),
            )
        case ActivityKind.AMOEBA_ANSWER | ActivityKind.PM_ANSWER:
            return AnswerFacts(
                retracted=_flag(row[0], "answers.retracted_at"),
                retract_reason=optional_text(row[1], "answers.retract_reason"),
                resume_outcome=None
                if row[2] is None
                else vocabulary(row[2], ResumeOutcome, "answers.resume_outcome"),
                resume_detail=optional_text(row[3], "answers.resume_detail"),
            )
        case ActivityKind.STANDING:
            return StandingFacts(
                withdrawn=_flag(row[0], "standing_answers.withdrawn_at"),
                withdraw_reason=optional_text(
                    row[1], "standing_answers.withdraw_reason"
                ),
            )
        case ActivityKind.RELEASE:
            return ReleaseFacts(version=optional_text(row[0], "releases.version"))
        case ActivityKind.WAKE:
            return WakeFacts(
                outcome=None
                if row[0] is None
                else vocabulary(row[0], WakeOutcome, "wakes.outcome"),
                deadline_at=decode_timestamp(row[1], "wakes.deadline_at"),
                exit_code=optional_integer(row[2], "wakes.exit_code"),
                detail=optional_text(row[3], "wakes.detail"),
            )
        case ActivityKind.REPORT:
            return ReportFacts(
                state=vocabulary(row[0], SessionState, "session_reports.state")
            )
        case ActivityKind.MESSAGE:
            return MessageFacts(
                state=vocabulary(row[0], UserMessageState, "messages.state"),
                reason=optional_text(row[1], "messages.reason"),
                expires_at=decode_timestamp(row[2], "messages.expires_at"),
                session_live=_flag(row[3], "whether the session is live"),
            )
        case ActivityKind.CASE:
            return CaseFacts(
                stored=status_from(
                    state=row[0], reason=row[1], closed_reason=row[2], changed_at=row[3]
                ),
                judge_by=optional_timestamp(row[4], "cases.judge_by"),
                closes_at=decode_timestamp(row[5], "cases.closes_at"),
            )
        case ActivityKind.NOTE | ActivityKind.SAID:
            return None


def _question_reason(
    event: ActivityEvent, value: object
) -> DeclineReason | ClosedReason | None:
    if value is None:
        return None
    if event is ActivityEvent.QUESTION_CLOSED:
        return vocabulary(value, ClosedReason, "questions.closed_reason")
    return vocabulary(value, DeclineReason, "questions.waiting_reason")


def _flag(value: object, column: str) -> bool:
    return integer(value, f"{column} is set") == 1
