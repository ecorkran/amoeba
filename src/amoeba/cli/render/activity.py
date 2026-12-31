"""The text of ``activity`` (slice 384): what happened, newest first, or one record.

Each line of the list says when, what, who, where and how it stands, then the texts,
each after whose words it is, then the name ``amoeba activity`` takes for its record.
A text is cut to the width here; its record has it whole.
"""

from __future__ import annotations

import shlex
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Final

from amoeba.cli.render.activity_record import record_lines
from amoeba.cli.render.case import STATE_WORDS, reason_text
from amoeba.cli.render.commands import mark_read_command
from amoeba.cli.render.printable import printable_model
from amoeba.cli.render.standing import EVERYTHING
from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.text import (
    SEPARATOR,
    TIME_FORMAT,
    command_line,
    indented,
    one_line,
    prose_line,
    was_cut,
)
from amoeba.operations.activity_models import (
    ActivityLineView,
    ActivityOutcome,
    ActivityResult,
)
from amoeba.operations.answer_case import CLOSED_WORDS
from amoeba.operations.names import OperationName
from amoeba.operations.shown_commands import amoeba_command
from amoeba.store.activity_position import position_from_text
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.row_values import decode_timestamp
from amoeba.store.vocabulary import ActivityEvent, ActivityKind, ClosedReason

NOTHING_TO_LIST: Final = "Nothing to list."
NO_LINE_SO_FAR: Final = "Nothing to list so far."
CUT_NOTE: Final = (
    f"Cut text is whole in: {amoeba_command(OperationName.ACTIVITY, '<kind>:<id>')}"
)
#: For an opened case that Amoeba decided and the agent did not decline.
DECIDED_WORDS: Final = "Amoeba decided"
BEFORE_FLAG: Final = "--before"


class Speaker(StrEnum):
    """Whose words a text is."""

    AGENT = "agent"
    AMOEBA = "Amoeba"
    PM = "PM"
    #: Of a case that was closed: a line has no door, and only words from the page are
    #: the PM's own (324, D5). The case's record says which it is.
    ANSWER = "answer"
    REASON = "reason"


@dataclass(frozen=True)
class EventText:
    """An event's words, and whose its texts are; ``None`` where it has no text."""

    words: str
    text: Speaker | None = None
    about: Speaker | None = None


def event_text(event: ActivityEvent) -> EventText:
    """One place for every event's words. A closed question's text is the PM's only
    when they dismissed it, which :func:`_speaker` sees to."""
    match event:
        case ActivityEvent.REQUEST_SENT:
            return EventText("request sent", Speaker.AGENT)
        case ActivityEvent.REQUEST_ENDED:
            return EventText("request ended", Speaker.AGENT, Speaker.AGENT)
        case ActivityEvent.NOTE_SENT:
            return EventText("note sent", Speaker.AGENT)
        case ActivityEvent.QUESTION_ASKED:
            return EventText("question asked", Speaker.AGENT)
        case ActivityEvent.QUESTION_CLOSED:
            return EventText("question closed", Speaker.AMOEBA, Speaker.AGENT)
        case ActivityEvent.AMOEBA_ANSWERED:
            return EventText("Amoeba answered", Speaker.AMOEBA, Speaker.AGENT)
        case ActivityEvent.PM_ANSWERED:
            return EventText("PM answered", Speaker.PM, Speaker.AGENT)
        case ActivityEvent.STANDING_GIVEN:
            return EventText("standing answer given", Speaker.PM)
        case ActivityEvent.RELEASE_REPORTED:
            return EventText("release reported", Speaker.AGENT)
        case ActivityEvent.RELEASE_VERSIONED:
            return EventText("release versioned", Speaker.AGENT)
        case ActivityEvent.WAKE_STARTED:
            return EventText("wake started")
        case ActivityEvent.SESSION_REPORTED:
            return EventText("session reported", Speaker.AGENT)
        case ActivityEvent.USER_SAID:
            return EventText("PM said", Speaker.PM, Speaker.AGENT)
        case ActivityEvent.MESSAGE_SENT:
            return EventText("message sent", Speaker.PM, Speaker.AGENT)
        case ActivityEvent.MESSAGE_ENDED:
            return EventText("message ended", Speaker.AGENT, Speaker.PM)
        case ActivityEvent.CASE_OPENED:
            return EventText("case opened", Speaker.AMOEBA, Speaker.AGENT)
        case ActivityEvent.CASE_CLOSED:
            return EventText("case closed", Speaker.PM, Speaker.AGENT)


def render_activity(result: ActivityResult, *, paint: Painter = PLAIN) -> str:
    """The list or the record, after the notice on its texts."""
    result = printable_model(result)
    if result.outcome is ActivityOutcome.REJECTED:
        return _rejected(result)
    blocks = [] if result.notice is None else [[result.notice]]
    if result.record is not None:
        blocks.append(record_lines(result.record, paint))
    else:
        blocks += [_unread(result, paint), _list(result, paint), _older(result)]
    return "\n\n".join("\n".join(block) for block in blocks if block) + "\n"


def _rejected(result: ActivityResult) -> str:
    """Why it was refused, whole: the end of a problem says what to give instead."""
    code = result.outcome if result.rejection is None else result.rejection
    heads = (f"rejected: {code.value}: {one_line(each)}" for each in result.problems)
    return "\n".join(heads) + "\n"


def _unread(result: ActivityResult, paint: Painter) -> list[str]:
    """How many answers and cases are unread, and what marks them read when that is
    safe."""
    count = result.unread_count
    if count is None:
        return []
    what = "answer or case is" if count == 1 else "answers and cases are"
    head = (
        f"{count} {what} not marked read (marker at {result.marker}, "
        f"cases marker at {result.cases_marker})"
    )
    lines = [paint(head, Tone.HEADING)]
    through = (result.read_through, result.cases_read_through)
    if through != (None, None):
        lines.append("when you have read them:")
        lines.append(command_line(mark_read_command(*through), 1))
    return lines


def _list(result: ActivityResult, paint: Painter) -> list[str]:
    if not result.lines:
        return [NOTHING_TO_LIST if result.next is None else NO_LINE_SO_FAR]
    shown = [row for line in result.lines for row in _line(line, paint)]
    cut = any(was_cut(*text) for line in result.lines for text in _texts(line))
    return [*shown, *([CUT_NOTE] if cut else [])]


def _older(result: ActivityResult) -> list[str]:
    """How far back the list looked and how to go on, with no line in it too."""
    if result.next is None:
        return []
    return [
        f"This looked back to {_when(position_from_text(result.next).at)} UTC. "
        "For older lines, add to the same command:",
        command_line(f"{BEFORE_FLAG} {shlex.quote(result.next)}", 1),
    ]


def _when(at: str) -> str:
    return _moment(decode_timestamp(at, "the time of a position"))


def _moment(at: datetime) -> str:
    return f"{at.astimezone(UTC):{TIME_FORMAT}}"


def _line(line: ActivityLineView, paint: Painter) -> list[str]:
    words = paint(_words(line), Tone.TABLE_HEADER)
    now, why = _state(line)
    state = " ".join(
        part for part in (now, None if why is None else f"({why})") if part is not None
    )
    facts = (
        _who(line),
        None if line.machine is None else f"on {line.machine}",
        state,
    )
    head = SEPARATOR.join((_moment(line.at), words, *(fact for fact in facts if fact)))
    record = shlex.quote(f"{line.kind}:{line.id}")
    return [
        one_line(head),
        *(prose_line(prefix, text) for prefix, text in _texts(line)),
        command_line(record),
    ]


def _words(line: ActivityLineView) -> str:
    """What happened; an opened case that is settled says it as the decision it is."""
    if line.event is ActivityEvent.CASE_OPENED and line.state == CaseState.SETTLED:
        return DECIDED_WORDS
    return event_text(line.event).words


def _state(line: ActivityLineView) -> tuple[str | None, str | None]:
    """The line's state and why, as they are given, but a case's in words."""
    if line.kind is not ActivityKind.CASE:
        return line.state, line.detail
    state = STATE_WORDS[CaseState(line.state)]
    if line.detail is None:
        return state, None
    if line.event is ActivityEvent.CASE_CLOSED:
        return state, CLOSED_WORDS[CaseClosedReason(line.detail)]
    return state, reason_text(CaseReason(line.detail))


def _who(line: ActivityLineView) -> str:
    """``one to two``, ``one to program x``, or the one of them there is."""
    if line.event is ActivityEvent.STANDING_GIVEN:
        reach = line.to.name if line.to is not None else EVERYTHING
        return f"for {reach if line.to_program is None else _program(line)}"
    to = _program(line) if line.to is None else line.to.name
    member = None if line.member is None else line.member.name
    return " to ".join(name for name in (member, to) if name)


def _program(line: ActivityLineView) -> str:
    return "" if line.to_program is None else f"program {line.to_program}"


def _texts(line: ActivityLineView) -> list[tuple[str, str]]:
    """What the line answers or ends, then its own text, each after its speaker."""
    told = event_text(line.event)
    spoken = ((told.about, line.about), (_speaker(line, told), line.text))
    return [
        (indented(f"{speaker}: ", 2), text)
        for speaker, text in spoken
        if speaker is not None and text is not None
    ]


#: What closed a case that no message or typed words of the PM's did.
_CASE_CLOSED_BY: Final[dict[str | None, Speaker]] = {
    CaseClosedReason.ANSWERED: Speaker.ANSWER,
    CaseClosedReason.DISMISSED: Speaker.REASON,
}


def _speaker(line: ActivityLineView, told: EventText) -> Speaker | None:
    dismissed = line.detail == ClosedReason.DISMISSED
    if line.event is ActivityEvent.QUESTION_CLOSED and dismissed:
        return Speaker.PM
    if line.event is ActivityEvent.CASE_CLOSED:
        return _CASE_CLOSED_BY.get(line.detail, told.text)
    return told.text
