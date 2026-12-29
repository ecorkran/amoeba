"""The text of bare ``list`` (slice 269, D5): the ``Here`` line, every member
as ``list members`` shows them, the caller's marked, and, with ``--all``, what settled
recently. Pure: no I/O."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Final

from amoeba.cli.render.commands import SETTLED_JSON_COMMAND
from amoeba.cli.render.here import here_line
from amoeba.cli.render.registry import members_lines
from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.table import table
from amoeba.cli.render.text import (
    covered_program,
    indented,
    scope_text,
    section_title,
)
from amoeba.operations.list_view import DefaultListView, SettledEntry
from amoeba.store.answer_values import AnsweredBy
from amoeba.store.vocabulary import ClosedReason

SETTLED_TITLE: Final = "Settled"
SETTLED_HEADERS: Final = ("When", "Member", "Ended", "Question")
CUT_QUESTION_NOTE: Final = f"A question cut with … is whole in: {SETTLED_JSON_COMMAND}"
SETTLED_DATE_FORMAT: Final = "%Y-%m-%d"
ENDED_TEXT: Final = {
    AnsweredBy.PM: "answered by you",
    AnsweredBy.ANSWERER: "answered automatically",
    ClosedReason.DISMISSED: "dismissed",
    ClosedReason.RUN_MOVED_ON: "closed: the run moved on",
    ClosedReason.RUN_GONE: "closed: Squadron no longer knows the run",
    ClosedReason.MACHINE_REMOVED: "closed: its machine was removed",
}


def render_default_list(
    view: DefaultListView,
    *,
    program: str | None,
    home: Path,
    paint: Painter = PLAIN,
) -> str:
    """``program`` is the ``--program`` asked for, if any: it alone narrows what
    settled. The members title comes from the programs the view covers."""
    members = members_lines(
        view.members,
        program=covered_program(view.programs),
        here=view.here.member_id,
        home=home,
        paint=paint,
    )
    blocks = [here_line(view.here), "\n".join(members)]
    if view.settled:
        blocks.append("\n".join(_settled_lines(view.settled, program, paint)))
    return "\n\n".join(blocks) + "\n"


def _settled_lines(
    entries: Sequence[SettledEntry], program: str | None, paint: Painter
) -> list[str]:
    rows = [
        [
            entry.settled_at.strftime(SETTLED_DATE_FORMAT),
            entry.member_name or f"{entry.member_id} (not in Context Forge)",
            ENDED_TEXT[entry.ended],
            entry.question,
        ]
        for entry in entries
    ]
    shown = table(SETTLED_HEADERS, rows, paint, prose_last=True)
    title = paint(section_title(SETTLED_TITLE, scope_text(program)), Tone.HEADING)
    note = [indented(CUT_QUESTION_NOTE)] if shown.was_cut else []
    return [title, *shown.lines, *note]
