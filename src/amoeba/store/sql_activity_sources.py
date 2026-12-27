"""The sources of the activity list: one for each event (slice 384, D1).

A new event's source goes last, as the event does in ``ActivityEvent``.
"""

from __future__ import annotations

from typing import Final

from amoeba.answering.values import AnsweredBy
from amoeba.store.sql_activity import Source
from amoeba.store.sql_activity_filters import (
    NOTE_MEMBER,
    NOTE_PROGRAM,
    STANDING_MEMBER,
    STANDING_PROGRAM,
    UNREAD_ANSWER,
    WAKE_MACHINE,
    in_program,
    is_one_of,
)
from amoeba.store.sql_messages import ENDED_MESSAGE
from amoeba.store.vocabulary import (
    ActivityEvent,
    MessageKind,
    QuestionState,
    SaidSource,
)

#: A line's text is cut to this (D5). One character more is read, which says whether
#: there was more.
LINE_TEXT_MAX_CHARS: Final = 300
_READ_CHARS: Final = LINE_TEXT_MAX_CHARS + 1


def _columns(  # noqa: PLR0913 - one for each column every source selects
    *,
    member: str = "NULL",
    to_member: str = "NULL",
    program: str = "NULL",
    machine: str = "NULL",
    session: str = "NULL",
    text: str = "NULL",
    about: str = "NULL",
) -> str:
    """The columns every source selects after its time and key."""
    return ", ".join((member, to_member, program, machine, session, text, about))


def _start_of(column: str) -> str:
    return f"substr({column}, 1, {_READ_CHARS})"


def _end_of(column: str) -> str:
    """The agent's text before recorded words, whose question comes last."""
    return f"substr({column}, -{_READ_CHARS})"


_REQUEST_ROW: Final = f"r.kind = '{MessageKind.REQUEST.value}'"
_NOTE_ROW: Final = f"r.kind = '{MessageKind.NOTE.value}'"
_REQUEST_FACTS: Final = "r.state, r.expires_at"

#: Whether Amoeba answered the question ``r``: its answer's line stands for both.
_AMOEBA_ANSWERED: Final = (
    "EXISTS (SELECT 1 FROM answers AS given INDEXED BY answers_of_question "
    "WHERE given.run_id = r.run_id AND given.paused_at = r.paused_at "
    f"AND given.answered_by = '{AnsweredBy.ANSWERER.value}')"
)
#: ``CROSS JOIN`` keeps the answers first, in their index's order.
_QUESTION_OF_ANSWER: Final = (
    "CROSS JOIN questions AS asked "
    "ON asked.run_id = r.run_id AND asked.paused_at = r.paused_at"
)
_ANSWER_COLUMNS: Final = _columns(
    member="asked.member_id",
    text=_start_of("r.answer"),
    about=_start_of("asked.question"),
)
_ANSWER_FACTS: Final = (
    f"r.retracted_at IS NOT NULL, {_start_of('r.retract_reason')}, r.resume_outcome, "
    f"{_start_of('r.resume_detail')}"
)
_RELEASE_COLUMNS: Final = _columns(member="r.member_id", text=_start_of("r.changed"))

#: The session whose newest kept report names the words' conversation. The record's own
#: ``session_id`` is the client's conversation and never a session of Amoeba's.
_SESSION_OF_WORDS: Final = (
    "(SELECT told.session_id FROM session_reports AS told "
    "INDEXED BY session_reports_conversation WHERE told.conversation_id = r.session_id "
    "ORDER BY told.report_id DESC LIMIT 1)"
)
#: Whose checkout, on the machine the words were typed on, is the project they were
#: typed in (D3).
_HOME_OF_WORDS: Final = (
    "LEFT JOIN machines AS place ON place.name = r.machine "
    "LEFT JOIN checkouts AS home ON home.machine_id = place.machine_id "
    "AND home.cf_project_id = r.project_id"
)

#: One source for each event, in D1's order.
SOURCES: Final[tuple[Source, ...]] = (
    Source(
        event=ActivityEvent.REQUEST_SENT,
        table="messages",
        index="messages_sent",
        time="r.created_at",
        keys=("r.message_id",),
        member_clause=is_one_of("r.from_member", "r.to_member"),
        program_clause=in_program("r.from_member", "r.to_member"),
        columns=_columns(
            member="r.from_member",
            to_member="r.to_member",
            text=_start_of("r.subject"),
        ),
        facts=_REQUEST_FACTS,
        condition=_REQUEST_ROW,
    ),
    Source(
        event=ActivityEvent.REQUEST_ENDED,
        table="messages",
        index="messages_ended",
        time="r.state_changed_at",
        keys=("r.message_id",),
        member_clause=is_one_of("r.from_member", "r.to_member"),
        program_clause=in_program("r.from_member", "r.to_member"),
        columns=_columns(
            member="r.from_member",
            to_member="r.to_member",
            text=_start_of("COALESCE(r.result, r.reason)"),
            about=_start_of("r.subject"),
        ),
        facts=_REQUEST_FACTS,
        # As the index spells it: SQLite uses a partial index for the same list only.
        index_condition=f"r.{ENDED_MESSAGE}",
        condition=_REQUEST_ROW,
    ),
    Source(
        event=ActivityEvent.NOTE_SENT,
        table="messages",
        index="messages_sent",
        time="r.created_at",
        keys=("r.message_id",),
        member_clause=NOTE_MEMBER,
        program_clause=NOTE_PROGRAM,
        columns=_columns(
            member="r.from_member",
            to_member="r.to_member",
            program="r.to_program",
            text=_start_of("r.subject"),
        ),
        facts="NULL",
        condition=_NOTE_ROW,
    ),
    Source(
        event=ActivityEvent.QUESTION_ASKED,
        table="questions",
        index="questions_asked",
        time="r.claimed_at",
        keys=("r.run_id", "r.paused_at"),
        member_clause=is_one_of("r.member_id"),
        program_clause=in_program("r.member_id"),
        columns=_columns(member="r.member_id", text=_start_of("r.question")),
        facts="r.state, r.waiting_reason",
        condition=f"NOT {_AMOEBA_ANSWERED}",
    ),
    Source(
        event=ActivityEvent.QUESTION_CLOSED,
        table="questions",
        index="questions_closed",
        time="r.closed_at",
        keys=("r.run_id", "r.paused_at"),
        member_clause=is_one_of("r.member_id"),
        program_clause=in_program("r.member_id"),
        columns=_columns(
            member="r.member_id",
            text=_start_of("r.closed_detail"),
            about=_start_of("r.question"),
        ),
        facts="r.state, r.closed_reason",
        index_condition=f"r.state = '{QuestionState.CLOSED.value}'",
    ),
    Source(
        event=ActivityEvent.AMOEBA_ANSWERED,
        table="answers",
        index="answers_recorded",
        time="r.recorded_at",
        keys=("r.seq",),
        member_clause=is_one_of("asked.member_id"),
        program_clause=in_program("asked.member_id"),
        columns=_ANSWER_COLUMNS,
        facts=_ANSWER_FACTS,
        unread_clause=UNREAD_ANSWER,
        condition=f"r.answered_by = '{AnsweredBy.ANSWERER.value}'",
        joins=_QUESTION_OF_ANSWER,
    ),
    Source(
        event=ActivityEvent.PM_ANSWERED,
        table="answers",
        index="answers_recorded",
        time="r.recorded_at",
        keys=("r.seq",),
        member_clause=is_one_of("asked.member_id"),
        program_clause=in_program("asked.member_id"),
        columns=_ANSWER_COLUMNS,
        facts=_ANSWER_FACTS,
        unread_clause=UNREAD_ANSWER,
        condition=f"r.answered_by = '{AnsweredBy.PM.value}'",
        joins=_QUESTION_OF_ANSWER,
    ),
    Source(
        event=ActivityEvent.STANDING_GIVEN,
        table="standing_answers",
        index="standing_answers_given",
        time="r.given_at",
        keys=("r.id",),
        member_clause=STANDING_MEMBER,
        program_clause=STANDING_PROGRAM,
        columns=_columns(
            to_member="r.member_id", program="r.program_id", text=_start_of("r.text")
        ),
        facts=f"r.withdrawn_at IS NOT NULL, {_start_of('r.withdraw_reason')}",
    ),
    Source(
        event=ActivityEvent.RELEASE_REPORTED,
        table="releases",
        index="releases_reported",
        time="r.reported_at",
        keys=("r.seq",),
        member_clause=is_one_of("r.member_id"),
        program_clause=in_program("r.member_id"),
        columns=_RELEASE_COLUMNS,
        facts="r.version",
    ),
    Source(
        event=ActivityEvent.RELEASE_VERSIONED,
        table="releases",
        index="releases_versioned",
        time="r.versioned_at",
        keys=("r.seq",),
        member_clause=is_one_of("r.member_id"),
        program_clause=in_program("r.member_id"),
        columns=_RELEASE_COLUMNS,
        facts="r.version",
        # One reported with its version, or corrected, is one line at one time.
        condition="r.versioned_at > r.reported_at",
    ),
    Source(
        event=ActivityEvent.WAKE_STARTED,
        table="wakes",
        index="wakes_started_order",
        time="r.started_at",
        keys=("r.wake_id",),
        member_clause=is_one_of("r.member_id"),
        program_clause=in_program("r.member_id"),
        machine_clause=WAKE_MACHINE,
        columns=_columns(member="r.member_id", machine="place.name"),
        facts=f"r.outcome, r.deadline_at, r.exit_code, {_start_of('r.detail')}",
        joins="LEFT JOIN machines AS place ON place.machine_id = r.machine_id",
    ),
    Source(
        event=ActivityEvent.SESSION_REPORTED,
        table="session_reports",
        index="session_reports_reported",
        time="r.reported_at",
        keys=("r.report_id",),
        member_clause=is_one_of("r.member_id"),
        program_clause=in_program("r.member_id"),
        machine_clause=is_one_of("r.machine"),
        columns=_columns(
            member="r.member_id",
            machine="r.machine",
            session="r.session_id",
            text=_start_of("r.line"),
        ),
        facts="r.state",
    ),
    Source(
        event=ActivityEvent.USER_SAID,
        table="said_records",
        index="said_records_written",
        time="r.written_at",
        keys=("r.id",),
        member_clause=is_one_of("home.member_id"),
        program_clause=in_program("home.member_id"),
        machine_clause=is_one_of("r.machine"),
        columns=_columns(
            member="home.member_id",
            machine="r.machine",
            session=_SESSION_OF_WORDS,
            text=_start_of("r.text"),
            about=_end_of("r.question"),
        ),
        facts="NULL",
        # Words typed on the page are a message's, which has its own lines (386, D7).
        condition=f"r.source = '{SaidSource.SESSION.value}' AND r.expires_at > ?",
        condition_takes_now=True,
        joins=_HOME_OF_WORDS,
    ),
)
