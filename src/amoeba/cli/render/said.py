"""The text of ``said`` (slice 271, D4): one record in full, or a list of records.

The question is always labeled as the agent's: only the words under "The user said"
are the user's. Control characters are written out.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Final

from amoeba.cli.render.printable import printable_model
from amoeba.cli.render.simple import rejected_text
from amoeba.cli.render.style import PLAIN, Painter
from amoeba.cli.render.table import EMPTY_MARK, table
from amoeba.cli.render.text import TIME_FORMAT, wrapped
from amoeba.operations.said_models import (
    SAID_QUESTION_MAX_CHARS,
    SAID_TEXT_MAX_CHARS,
    SaidOutcome,
    SaidRecordView,
    SaidResult,
)
from amoeba.store.vocabulary import SaidSource

#: How much of a session id a list row shows.
SESSION_SHOWN_CHARS: Final = 8
NOTHING_SAID_BEFORE: Final = (
    "The agent had said: (nothing; this was the first message of the session)"
)
#: Where the words of a page's record were typed, and one that answers nothing (386).
TYPED_ON_THE_PAGE: Final = "typed on Amoeba's page"
NO_QUESTION: Final = "It answers no question of an agent's."
EXPIRED_REASON: Final = "records are deleted when their keep time ends"
NO_RECORDS: Final = "no records"
_GAP: Final = "   "


def render_said(result: SaidResult, *, paint: Painter = PLAIN) -> str:
    result = printable_model(result)
    match result.outcome:
        case SaidOutcome.SHOWN:
            if result.record is None:
                raise ValueError("a shown result has no record")
            return _text(record_text_lines(result.record))
        case SaidOutcome.LISTED:
            return _text(_list(result.records, paint))
        case SaidOutcome.EXPIRED:
            return _text([f"said {result.number} has expired: {EXPIRED_REASON}"])
        case SaidOutcome.REJECTED:
            code = None if result.rejection is None else result.rejection.value
            return rejected_text(code, result.problems)


def _text(lines: list[str]) -> str:
    return "\n".join(lines) + "\n"


def _when(written_at: datetime) -> str:
    return f"{written_at.astimezone(UTC):{TIME_FORMAT}}"


def record_text_lines(record: SaidRecordView) -> list[str]:
    """One record in full; ``activity`` shows it so too."""
    return [
        *_origin(record),
        "",
        *_question(record),
        "",
        _words_label(record),
        *wrapped(record.text),
    ]


def _origin(record: SaidRecordView) -> list[str]:
    """The record's number, when, and where the words were given."""
    head = (f"said {record.id}", f"{_when(record.written_at)} UTC")
    if record.source is SaidSource.PAGE:
        return [_GAP.join((*head, TYPED_ON_THE_PAGE))]
    place = (record.machine, record.project_id, record.directory)
    return [
        _GAP.join((*head, *(part or EMPTY_MARK for part in place))),
        f"session  {record.session_id}",
    ]


def _question(record: SaidRecordView) -> list[str]:
    if record.question is None:
        on_page = record.source is SaidSource.PAGE
        return [NO_QUESTION if on_page else NOTHING_SAID_BEFORE]
    if not record.question_cut:
        return ["The agent had said or asked:", *wrapped(record.question)]
    label = (
        f"The agent had said or asked (end, cut to {SAID_QUESTION_MAX_CHARS:,} "
        "characters):"
    )
    return [label, *wrapped(f"... {record.question}")]


def _words_label(record: SaidRecordView) -> str:
    if not record.text_cut:
        return "The user said:"
    return f"The user said (cut at {SAID_TEXT_MAX_CHARS:,} characters):"


def _list(records: tuple[SaidRecordView, ...], paint: Painter) -> list[str]:
    if not records:
        return [NO_RECORDS]
    rows = [
        (
            str(record.id),
            _when(record.written_at),
            (record.session_id or EMPTY_MARK)[:SESSION_SHOWN_CHARS],
            record.text,
        )
        for record in records
    ]
    headers = ("#", "when (UTC)", "session", "the user said")
    return table(headers, rows, paint, prose_last=True).lines
