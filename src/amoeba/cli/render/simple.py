"""The text of the one-result commands (slice 229, D2): answer, decisions, mark-read,
dismiss, retract and handle-pause.

The first line says what happened; a rejection is ``rejected: <code>: <detail>``.
Prose is cut to the width and commands are whole on their own line.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final

from amoeba.cli.render.case import CASES_HEADING, decided_case_lines
from amoeba.cli.render.commands import mark_read_command
from amoeba.cli.render.printable import printable, printable_model
from amoeba.cli.render.text import (
    SEPARATOR,
    TIME_FORMAT,
    command_line,
    indented,
    prose_line,
)
from amoeba.operations.answer import AnswerOutcome, AnswerResult
from amoeba.operations.answer_case import AnsweredCase, ClosedCase
from amoeba.operations.case_models import DecidedCase
from amoeba.operations.decisions_models import (
    DecisionsOutcome,
    DecisionsRecord,
    DecisionsResult,
)
from amoeba.operations.dismiss import DismissOutcome, DismissResult
from amoeba.operations.mark_read import MarkReadOutcome, MarkReadResult
from amoeba.operations.pause_models import HandlePauseOutcome, HandlePauseResult
from amoeba.operations.retract import RetractOutcome, RetractResult
from amoeba.operations.shown_commands import VIEW_SHOWN
from amoeba.operations.user_message_models import Writing
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.models import QuestionKey
from amoeba.store.vocabulary import ResumeOutcome

#: Whether the session that asked is told of an answer, and when it sees it.
_TOLD_WORDS: Final = {
    Writing.TOLD_AT_ONCE: "the session, which reads it when its turn ends",
    Writing.WHEN_IT_CHECKS: "the session, which reads it when it next checks",
    Writing.BEHIND: "nobody: that session needs an upgrade, so answer in its window",
    Writing.ENDED: "nobody: the session that asked is not running",
}
_NO_GUARDED_ACTION: Final = (
    "an answer from a terminal allows no guarded action, such as a release or a",
    "deletion: give that answer on the page",
)
_STILL_LISTED: Final = "its session stays listed while it waits"


def rejected_text(code: str | None, problems: Sequence[str]) -> str:
    label = code or "rejected"
    lines = [prose_line(f"rejected: {label}: ", problem) for problem in problems]
    return "\n".join(lines or [f"rejected: {label}"]) + "\n"


def _key_text(key: QuestionKey | None) -> str:
    return "" if key is None else f"{key.run_id} at {key.paused_at}"


def render_answer(result: AnswerResult) -> str:
    if result.outcome is AnswerOutcome.REJECTED:
        code = None if result.rejection is None else result.rejection.value
        return rejected_text(code, result.problems)
    if result.case is not None:
        return _answered_case(result.case)
    lines = ["recorded", indented(f"question: {_key_text(result.key)}")]
    if result.answer_seq is not None:
        lines.append(indented(f"answer: #{result.answer_seq}"))
    if result.waiting_on_machine is not None:
        waiting = result.waiting_on_machine
        called = "never" if waiting.last_called_at is None else waiting.last_called_at
        lines.append(
            indented(
                f"the run is on {waiting.machine}, which last called the hub at "
                f"{called}; it resumes at that machine's next call"
            )
        )
    if result.resume is not None:
        lines.append(indented(f"resume: {result.resume.outcome.value}"))
        if result.resume.outcome is not ResumeOutcome.RESUMED and result.resume.detail:
            lines.append(prose_line(indented("detail: ", 2), result.resume.detail))
    return "\n".join(lines) + "\n"


def _answered_case(case: AnsweredCase) -> str:
    """An answer given here is not recorded as the user's own words, so it allows less
    than one on the page (324, D5)."""
    lines = [
        "recorded",
        indented(f"case: {case.number}"),
        prose_line(indented("answer: "), printable(case.words)),
        indented(f"told: {_TOLD_WORDS[case.writing]}"),
        *(indented(line) for line in _NO_GUARDED_ACTION),
        command_line(VIEW_SHOWN),
    ]
    return "\n".join(lines) + "\n"


def _closed_case(outcome: DismissOutcome, case: ClosedCase) -> str:
    lines = [
        f"{outcome.value}: case {case.number}",
        indented(f"closed: {case.closed.value}"),
    ]
    if case.words:
        lines.append(prose_line(indented("detail: "), printable(case.words)))
    if outcome is DismissOutcome.DISMISSED:
        lines.append(indented(_STILL_LISTED))
    return "\n".join(lines) + "\n"


def render_dismiss(result: DismissResult) -> str:
    if result.outcome is DismissOutcome.REJECTED:
        code = None if result.rejection is None else result.rejection.value
        return rejected_text(code, result.problems)
    if result.case is not None:
        return _closed_case(result.outcome, result.case)
    lines = [f"{result.outcome.value}: {_key_text(result.key)}"]
    if result.closed_reason is not None:
        lines.append(indented(f"closed: {result.closed_reason.value}"))
    if result.closed_detail:
        lines.append(prose_line(indented("detail: "), result.closed_detail))
    return "\n".join(lines) + "\n"


def render_retract(result: RetractResult) -> str:
    if result.outcome is RetractOutcome.REJECTED:
        code = None if result.rejection is None else result.rejection.value
        return rejected_text(code, result.problems)
    lines = [f"{result.outcome.value}: answer #{result.answer_seq}"]
    if result.key is not None:
        lines.append(indented(f"question: {_key_text(result.key)}"))
    return "\n".join(lines) + "\n"


def render_mark_read(result: MarkReadResult) -> str:
    if result.outcome is MarkReadOutcome.REJECTED:
        code = None if result.rejection is None else result.rejection.value
        return rejected_text(code, result.problems)
    markers = (
        ("marker", result.previous, result.current),
        ("cases marker", result.cases_previous, result.cases_current),
    )
    # One line for each marker asked for, by its own two numbers.
    lines = [
        f"unchanged: {name} at {current}"
        if current == previous
        else f"moved: {name} {previous} -> {current}"
        for name, previous, current in markers
        if current is not None
    ]
    return "\n".join(lines) + "\n"


def render_decisions(result: DecisionsResult) -> str:
    if result.outcome is DecisionsOutcome.REJECTED:
        code = None if result.rejection is None else result.rejection.value
        return rejected_text(code, result.problems)
    if not result.records and not result.cases:
        return (
            f"no answers and no cases to show (marker at {result.marker}, "
            f"cases marker at {result.cases_marker})\n"
        )
    result = printable_model(result)
    lines = [] if result.notice is None else [result.notice]
    if result.records:
        count = len(result.records)
        lines.append(
            f"{count} answer{'s' if count != 1 else ''} (marker at {result.marker})"
        )
        for record in result.records:
            lines.extend(_record(record))
    if result.cases:
        lines.extend(_decided_cases(result.cases, first=not lines))
    if result.read_through is not None or result.cases_read_through is not None:
        command = mark_read_command(result.read_through, result.cases_read_through)
        lines.append("when you have read them:")
        lines.append(command_line(command, 1))
    return "\n".join(lines) + "\n"


def _decided_cases(cases: Sequence[DecidedCase], *, first: bool) -> list[str]:
    """The cases under their heading, each block after an empty line."""
    lines = [*([] if first else [""]), CASES_HEADING, ""]
    for case in cases:
        lines.extend((*decided_case_lines(case), ""))
    return lines


def _record(record: DecisionsRecord) -> list[str]:
    who = "you" if record.answered_by is AnsweredBy.PM else "the answerer"
    when = record.recorded_at.strftime(TIME_FORMAT)
    head = SEPARATOR.join(
        (f"#{record.seq}", when, record.member.name, f"answered by {who}")
    )
    lines = [
        indented(head),
        prose_line(indented("question: ", 2), record.question),
        prose_line(indented("answer: ", 2), record.answer),
    ]
    if record.retracted_at is not None:
        lines.append(
            prose_line(indented("retracted: ", 2), record.retract_reason or "")
        )
    return lines


def render_handle_pause(result: HandlePauseResult) -> str:
    """One line, nothing parses it: the hook's own output."""
    detail = f": {result.detail}" if result.detail else ""
    match result.outcome:
        case HandlePauseOutcome.RESUMED:
            line = "answered" + detail
        case HandlePauseOutcome.REFUSED:
            line = "answered, resume refused" + detail
        case HandlePauseOutcome.NOT_DELIVERED:
            line = "answered, not delivered" + detail
        case HandlePauseOutcome.WAITING_ON_PM:
            reason = (
                "" if result.waiting_reason is None else result.waiting_reason.value
            )
            line = f"waiting_on_pm: {reason}{detail}"
        case HandlePauseOutcome.SKIPPED:
            reason = "" if result.skip_reason is None else result.skip_reason.value
            line = f"skipped: {reason}{detail}"
        case HandlePauseOutcome.SUPERSEDED:
            line = "superseded" + detail
        case HandlePauseOutcome.HELD:
            line = f"held on request {result.request_id}{detail}"
    return prose_line("", line) + "\n"
