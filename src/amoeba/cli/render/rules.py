"""The text of ``list rules`` (slice 385, D1): one line for each rules file Amoeba reads
in a checkout, or the one line that says why there is none.

A file's path is last and never cut. A path or a reason comes from another machine's
disk, so its control characters are written out.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Final, assert_never

from amoeba.cli.render.commands import RULES_JSON_COMMAND
from amoeba.cli.render.printable import printable_model
from amoeba.cli.render.registry import NO_MEMBERS
from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.table import CONTINUED, Cell, table
from amoeba.cli.render.text import (
    TIME_FORMAT,
    how_long,
    indented,
    scope_text,
    section_title,
)
from amoeba.operations.list_rules import RulesRow, RulesState, RulesView
from amoeba.operations.rules_document import RulesFile

RULES_TITLE: Final = "Rules files"
RULES_HEADERS: Final = (
    "Member",
    "Machine",
    "Branch",
    "Commit",
    "Characters",
    "Changed",
    "File",
)
#: What stands in place of the files (``unreadable`` has its reason there).
NO_CHECKOUT_TEXT: Final = "no checkout on any machine"
NO_RULES_TEXT: Final = "reads no rules"
NOT_REPORTED_TEXT: Final = "not reported yet"
COMMITTED_NOTE: Final = "These are the committed files on the branch work merges into."
PATHS_IN_JSON_NOTE: Final = f"The path of each checkout: {RULES_JSON_COMMAND}"
#: How much of a commit's id is shown.
SHORT_COMMIT_CHARS: Final = 7
#: The Characters and Changed cells of a row with no file.
_NO_FILE_CELLS: Final = ("", "")


def render_rules(
    view: RulesView, *, program: str | None, now: datetime, paint: Painter = PLAIN
) -> str:
    """``program`` is the ``--program`` the view was asked for, if any."""
    if not view.rules:
        return NO_MEMBERS + "\n"
    shown = printable_model(view)
    rows = [line for row in shown.rules for line in _lines(row)]
    title = section_title(RULES_TITLE, scope_text(program))
    lines = [
        paint(title, Tone.HEADING),
        *table(RULES_HEADERS, rows, paint).lines,
        *(indented(note) for note in _notes(shown.rules, now)),
    ]
    return "\n".join(lines) + "\n"


def _lines(row: RulesRow) -> list[list[str | Cell]]:
    """A line for each file, with the checkout on the first; or the row's one line."""
    checkout: list[str | Cell] = [
        row.member_name,
        row.machine or "",
        row.target or "",
        (row.commit or "")[:SHORT_COMMIT_CHARS],
    ]
    instead = _instead_of_files(row)
    if instead is not None:
        return [[*checkout, *_NO_FILE_CELLS, instead]]
    continued: list[str | Cell] = [CONTINUED] * len(checkout)
    return [
        [*(checkout if index == 0 else continued), *_file_cells(file)]
        for index, file in enumerate(row.files)
    ]


def _instead_of_files(row: RulesRow) -> str | None:
    match row.state:
        case RulesState.NO_CHECKOUT:
            return NO_CHECKOUT_TEXT
        case RulesState.NO_RULES:
            return NO_RULES_TEXT
        case RulesState.NOT_REPORTED:
            return NOT_REPORTED_TEXT
        case RulesState.UNREADABLE:
            return row.problem or ""
        case RulesState.LISTED:
            return None
        case _:
            assert_never(row.state)


def _file_cells(file: RulesFile) -> tuple[str, str, str]:
    changed = datetime.fromisoformat(file.changed_at).astimezone(UTC)
    return (f"{file.chars:,}", changed.strftime(TIME_FORMAT), file.path)


def _notes(rows: Sequence[RulesRow], now: datetime) -> list[str]:
    """What the files are, how old each machine's report is, and where the paths are."""
    reported: dict[str, datetime | None] = {}
    for row in rows:
        if row.machine is not None:
            reported[row.machine] = row.reported_at or reported.get(row.machine)
    ages = [
        f"{machine}: has reported none of these yet"
        if at is None
        else f"{machine}: reported {how_long(at, now)} ago"
        for machine, at in sorted(reported.items())
    ]
    return [COMMITTED_NOTE, *ages, PATHS_IN_JSON_NOTE]
