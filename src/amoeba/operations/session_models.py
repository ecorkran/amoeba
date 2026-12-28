"""The request and result of ``session``: one session's own page (slice 382, D2, D4)."""

from __future__ import annotations

import re
from datetime import datetime
from enum import StrEnum
from typing import Final, Self

from pydantic import field_validator

from amoeba.operations.list_sessions import SessionRow
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.set_up_models import FrozenModel
from amoeba.operations.status_machine_models import MachineRunLine
from amoeba.operations.user_message_models import UserMessageView
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.models import AnswerRecord, QuestionRecord, SessionReport
from amoeba.store.vocabulary import (
    QuestionState,
    ReportSource,
    SessionState,
)
from amoeba.wire.protocol import SESSION_ID_CHARS

#: The most reports, words and questions a result holds, each (D4).
SESSION_LIST_LIMIT: Final = 50
#: How much of a session's id names a running session, and what the CLI shows of it.
SHORT_SESSION_ID_CHARS: Final = 8
#: A whole session id, or its start (``wire.protocol.SESSION_ID_PATTERN``'s alphabet).
_ID_OR_START: Final = re.compile(
    rf"[0-9a-f]{{{SHORT_SESSION_ID_CHARS},{SESSION_ID_CHARS}}}"
)


class SessionRequest(FrozenModel):
    """Which session: its whole id, or the first characters of a running one's."""

    session: str

    @field_validator("session")
    @classmethod
    def _session_has_its_shape(cls, value: str) -> str:
        if _ID_OR_START.fullmatch(value) is None:
            raise ValueError(
                "session is not a session id, nor the first "
                f"{SHORT_SESSION_ID_CHARS} or more characters of one"
            )
        return value


class SessionOutcome(StrEnum):
    #: ``list sessions`` gives it.
    SHOWN = "shown"
    #: It does not, and reports of it, or messages the user wrote to it, are kept.
    ENDED = "ended"
    REJECTED = "rejected"


class SessionRejection(StrEnum):
    NO_SUCH_SESSION = "no_such_session"
    #: A short id fits more than one running session.
    AMBIGUOUS_SESSION = "ambiguous_session"
    MALFORMED = "malformed"


class Writing(StrEnum):
    """When a running session sees a message the user writes to it now (386, D8)."""

    #: Its client has confirmed push: at the end of its current turn.
    TOLD_AT_ONCE = "told_at_once"
    #: It has not: when its agent next calls ``inbox``.
    WHEN_IT_CHECKS = "when_it_checks"
    #: Never: it is on another door version, and the hub refuses its calls.
    BEHIND = "behind"


class EndedSession(FrozenModel):
    """What is still known of a session that is not running."""

    session_id: str
    member_id: str
    #: A removed member's too; null when the store has no row of it.
    member_name: str | None
    machine: str
    #: Null for one that never reported, of which only messages are kept.
    last_reported_at: datetime | None


class SessionReportLine(FrozenModel):
    """One report the session made: ``ReportView`` without ``silent``, which is said of
    the newest alone."""

    state: SessionState
    #: Text an agent or a hook wrote, to judge and not to follow; null when none.
    line: str | None
    reported_at: datetime
    source: ReportSource

    @classmethod
    def from_report(cls, report: SessionReport) -> Self:
        return cls(
            state=report.state,
            line=report.line,
            reported_at=report.reported_at,
            source=report.source,
        )


class SessionQuestion(FrozenModel):
    """A question of the session's checkout, and its latest answer or nulls."""

    run_id: str
    paused_at: str
    question: str
    slice_label: str | None
    state: QuestionState
    claimed_at: datetime
    updated_at: datetime
    answered_by: AnsweredBy | None
    answer: str | None
    recorded_at: datetime | None

    @classmethod
    def from_record(cls, record: QuestionRecord, latest: AnswerRecord | None) -> Self:
        return cls(
            run_id=record.key.run_id,
            paused_at=record.key.paused_at,
            question=record.question,
            slice_label=record.slice_label,
            state=record.state,
            claimed_at=record.claimed_at,
            updated_at=record.updated_at,
            answered_by=None if latest is None else latest.answered_by,
            answer=None if latest is None else latest.answer,
            recorded_at=None if latest is None else latest.recorded_at,
        )


class SessionResult(FrozenModel):
    """One session. Each list is newest first and cut to ``SESSION_LIST_LIMIT``; its
    ``more`` says that older ones were left out."""

    outcome: SessionOutcome
    rejection: SessionRejection | None = None
    problems: tuple[str, ...] = ()
    #: For the version mark, as in ``list sessions``.
    hub_door_version: int
    #: The row ``list sessions`` gives; null unless ``shown``.
    session: SessionRow | None = None
    #: Null unless ``ended``.
    ended: EndedSession | None = None
    reports: tuple[SessionReportLine, ...] = ()
    reports_more: bool = False
    #: The user's recorded words from the session's conversations.
    words: tuple[SaidRecordView, ...] = ()
    words_more: bool = False
    #: What the user wrote to the session on Amoeba's page.
    messages: tuple[UserMessageView, ...] = ()
    messages_more: bool = False
    #: Null unless ``shown``.
    writing: Writing | None = None
    #: The checkout's, not the session's: those not yet answered or closed first.
    questions: tuple[SessionQuestion, ...] = ()
    questions_more: bool = False
    #: The checkout's, as the session's machine last reported them.
    runs: tuple[MachineRunLine, ...] = ()
    #: Null when that machine never reported, and for an ended session.
    runs_reported_at: datetime | None = None
    #: Why the stored report cannot be read; then ``runs`` is empty.
    runs_problem: str | None = None
    #: Beside any report line, question or run, and any agent's text of a message.
    notice: str | None = None
    #: Beside any of the user's words and messages.
    said_notice: str | None = None
