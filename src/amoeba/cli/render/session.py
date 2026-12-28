"""The text of ``session`` (slice 382, D2, D4): one session, its reports, the user's
words from it and messages to it, then its checkout's questions and runs.

A report's line and a message are whole. A word is cut to the width, as in ``said``'s
list, which shows it whole by its number. Directories are whole: the session's machine
may be another one, so none is written from ``~``.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Final

from amoeba.cli.render.machines import advice_lines, version_cell, version_mark
from amoeba.cli.render.sessions import STATE_WORDS, state_cell
from amoeba.cli.render.simple import rejected_text
from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.table import table
from amoeba.cli.render.text import (
    SEPARATOR,
    TIME_FORMAT,
    command_line,
    how_long,
    indented,
    prose_line,
    wrapped,
)
from amoeba.cli.render.user_message import user_message_lines
from amoeba.operations.list_sessions import SessionRow
from amoeba.operations.names import PROGRAM_NAME, OperationName
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.session_models import (
    EndedSession,
    SessionOutcome,
    SessionQuestion,
    SessionReportLine,
    SessionResult,
)
from amoeba.operations.shown_commands import answer_command
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.models import QuestionKey
from amoeba.store.vocabulary import QuestionState, ReportSource

NOT_RUNNING: Final = "This session is not running."
THIS_SESSION: Final = "This session"
THIS_CHECKOUT: Final = "From this checkout"
OLDER_NOT_SHOWN: Final = "Older ones are not shown."
NO_REPORTS: Final = "No reports."
NEVER_REPORTED: Final = "never reported"
YOUR_MESSAGES: Final = "Your messages to it"
NO_WORDS: Final = "No words of yours are on record from this session."
#: Beside ``NO_WORDS`` when no report came from a hook.
NO_HOOKS: Final = "Its client has no Amoeba hooks, or they have not run."
NO_QUESTIONS: Final = "No questions."
NO_OPEN_RUNS: Final = "No runs that are not completed."
WHOLE_WORD_NOTE: Final = (
    f"Cut text is whole in: {PROGRAM_NAME} {OperationName.SAID.cli_name} NUMBER"
)
REPORT_HEADERS: Final = ("when (UTC)", "State", "Source", "Doing")
WORD_HEADERS: Final = ("#", "when (UTC)", "you said")
RUN_HEADERS: Final = ("Run", "Pipeline", "Status", "Directory")
QUESTION_WORDS: Final = {
    QuestionState.CLAIMED: "being answered",
    QuestionState.WAITING_ON_PM: "waiting on you",
    QuestionState.WAITING_ON_REQUEST: "waiting on a request",
    QuestionState.ANSWERED: "answered",
    QuestionState.CLOSED: "closed",
}


def render_session(
    result: SessionResult, *, now: datetime, paint: Painter = PLAIN
) -> str:
    """The page as text: the notices, then a block for each part."""
    if result.outcome is SessionOutcome.REJECTED:
        code = None if result.rejection is None else result.rejection.value
        return rejected_text(code, result.problems)
    blocks = [[notice] for notice in (result.notice, result.said_notice) if notice]
    if result.ended is not None:
        blocks.append(_ended_head(result.ended, now, paint))
    if result.session is not None:
        blocks.append(_head(result.session, result.hub_door_version, now, paint))
    blocks.append(
        [
            paint(THIS_SESSION, Tone.HEADING),
            *_reports(result.reports, more=result.reports_more, paint=paint),
            *_words(result, paint),
            *_messages(result),
        ]
    )
    if result.session is not None:
        blocks.append(
            [
                paint(THIS_CHECKOUT, Tone.HEADING),
                *_questions(result.questions, more=result.questions_more),
                *_runs(result, result.session.machine, now, paint),
            ]
        )
    return "\n\n".join("\n".join(block) for block in blocks) + "\n"


def _head(
    row: SessionRow, hub_door_version: int, now: datetime, paint: Painter
) -> list[str]:
    mark = version_mark(row.door_version, row.behind, hub_door_version)
    state = state_cell(row.report, now)
    line = None if row.report is None else row.report.line
    facts = (
        row.client,
        row.machine,
        row.directory,
        f"up {how_long(row.started_at, now)}",
        *row.programs,
        version_cell(row.client_version, mark).text,
    )
    return [
        SEPARATOR.join((row.member_name, _painted(state.text, state.tone, paint))),
        *([] if line is None else wrapped(line)),
        SEPARATOR.join(fact for fact in facts if fact),
        *advice_lines(hub_door_version, {mark}, set()),
    ]


def _painted(text: str, tone: Tone | None, paint: Painter) -> str:
    return text if tone is None else paint(text, tone)


def _ended_head(ended: EndedSession, now: datetime, paint: Painter) -> list[str]:
    reported_at = ended.last_reported_at
    return [
        paint(NOT_RUNNING, Tone.HEADING),
        SEPARATOR.join(
            (
                ended.member_name or ended.member_id,
                ended.machine,
                NEVER_REPORTED
                if reported_at is None
                else f"last reported {_when(reported_at)} UTC, "
                f"{how_long(reported_at, now)} ago",
            )
        ),
    ]


def _when(moment: datetime) -> str:
    return f"{moment.astimezone(UTC):{TIME_FORMAT}}"


def _older(*, more: bool) -> list[str]:
    return [indented(OLDER_NOT_SHOWN)] if more else []


def _reports(
    reports: Sequence[SessionReportLine], *, more: bool, paint: Painter
) -> list[str]:
    if not reports:
        return [indented(NO_REPORTS)]
    rows = [
        (
            _when(report.reported_at),
            STATE_WORDS[report.state],
            report.source.value,
            report.line or "",
        )
        for report in reports
    ]
    return [
        "Reports",
        *table(REPORT_HEADERS, rows, paint, wrap_last=True).lines,
        *_older(more=more),
    ]


def _words(result: SessionResult, paint: Painter) -> list[str]:
    if not result.words:
        hooked = any(report.source is ReportSource.HOOK for report in result.reports)
        return [indented(NO_WORDS), *([] if hooked else [indented(NO_HOOKS)])]
    shown = table(
        WORD_HEADERS, [_word_row(word) for word in result.words], paint, prose_last=True
    )
    return [
        "Your words",
        *shown.lines,
        *([indented(WHOLE_WORD_NOTE)] if shown.was_cut else []),
        *_older(more=result.words_more),
    ]


def _messages(result: SessionResult) -> list[str]:
    """What the user wrote to it on the page; nothing when there is none."""
    if not result.messages:
        return []
    blocks = [line for each in result.messages for line in user_message_lines(each, 1)]
    return [YOUR_MESSAGES, *blocks, *_older(more=result.messages_more)]


def _word_row(word: SaidRecordView) -> tuple[str, str, str]:
    return (str(word.id), _when(word.written_at), word.text)


def _questions(questions: Sequence[SessionQuestion], *, more: bool) -> list[str]:
    if not questions:
        return [indented(NO_QUESTIONS)]
    lines = [line for question in questions for line in _question(question)]
    return ["Questions", *lines, *_older(more=more)]


def _question(question: SessionQuestion) -> list[str]:
    head = (QUESTION_WORDS[question.state], question.run_id, question.slice_label)
    lines = [
        indented(SEPARATOR.join(part for part in head if part)),
        prose_line(indented("question: ", 2), question.question),
    ]
    if question.answer is not None:
        who = "you" if question.answered_by is AnsweredBy.PM else "the answerer"
        lines.append(prose_line(indented(f"{who} answered: ", 2), question.answer))
    if question.state is QuestionState.WAITING_ON_PM:
        key = QuestionKey(question.run_id, question.paused_at)
        lines.append(command_line(answer_command(key)))
    return lines


def _runs(
    result: SessionResult, machine: str, now: datetime, paint: Painter
) -> list[str]:
    if result.runs_reported_at is None:
        command = f"`{PROGRAM_NAME} {OperationName.STATUS.cli_name}`"
        never = f"{machine} has not reported its runs. {command} there reports them."
        return [indented(never)]
    heading = (
        f"Runs, as {machine} reported {how_long(result.runs_reported_at, now)} ago"
    )
    if result.runs_problem is not None:
        return [heading, indented(f"unreadable: {result.runs_problem}")]
    if not result.runs:
        return [heading, indented(NO_OPEN_RUNS)]
    rows = [
        (run.run_id, run.pipeline, run.status, run.directory or "")
        for run in result.runs
    ]
    return [heading, *table(RUN_HEADERS, rows, paint).lines]
