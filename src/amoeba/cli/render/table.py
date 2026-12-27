"""One table, laid out like ``cf list slices`` (slice 269, D1). Pure: no I/O.

A two-space indent, two spaces between columns, a header row, a rule of ``─`` as wide as
each column, no trailing spaces. Widths come from the plain text and a tone is applied
after padding, so removing the color gives back exactly the plain output.

A row is one line. The last column may be prose: cut to what the other columns leave of
:data:`~amoeba.cli.render.text.COLUMNS` (``prose_last``), or wrapped to that width
(``wrap_last``). A path column is simply last and given neither, so it is never cut.
"""

from __future__ import annotations

import textwrap
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path, PurePath
from typing import Final

from amoeba.cli.render.style import Painter, Tone
from amoeba.cli.render.text import COLUMNS, INDENT, cut, one_line

#: Yes, not yet, and the cell with no value.
YES_MARK: Final = "✓"
OPEN_MARK: Final = "○"
EMPTY_MARK: Final = "—"
#: The least a prose column is given, however wide the other columns are.
PROSE_MIN_COLUMNS: Final = 20
HOME_MARK: Final = "~"
_RULE_CHARACTER: Final = "─"
_GAP: Final = "  "


@dataclass(frozen=True)
class Cell:
    """A cell's text and, when it means something, its color."""

    text: str
    tone: Tone | None = None
    #: The value is the row above's: an empty text stays blank.
    continues: bool = False


#: A cell of a row that goes on from the one above it.
CONTINUED: Final = Cell("", continues=True)


@dataclass(frozen=True)
class Table:
    """A table's lines, and whether a cell was cut short, so the caller can name where
    the whole text is."""

    lines: list[str]
    was_cut: bool


def short_path(path: str, home: Path) -> str:
    """``path`` with ``home`` written ``~``; a path elsewhere is returned as given.

    For a path on the calling machine only: another machine's home is not this one.
    """
    candidate = PurePath(path)
    if candidate == home:
        return HOME_MARK
    if not candidate.is_relative_to(home):
        return path
    return f"{HOME_MARK}/{candidate.relative_to(home)}"


def table(
    headers: Sequence[str],
    rows: Sequence[Sequence[str | Cell]],
    paint: Painter,
    *,
    prose_last: bool = False,
    wrap_last: bool = False,
) -> Table:
    """``rows`` under ``headers``. A plain string is a cell with no tone, and an empty
    one prints :data:`EMPTY_MARK`; :data:`CONTINUED` prints nothing.

    ``prose_last`` cuts the last column to the width left; ``wrap_last`` makes it prose
    too and wraps it instead, onto continuation lines that start at its column.
    """
    cells = [_cells(row, keep_lines=wrap_last) for row in rows]
    was_cut = False
    if wrap_last:
        cells = _wrapped_rows(cells, _prose_width(headers, cells))
    elif prose_last:
        cells, was_cut = _cut_rows(cells, _prose_width(headers, cells))
    widths = [
        max([len(header), *(len(row[column].text) for row in cells)])
        for column, header in enumerate(headers)
    ]
    head = [Cell(header, Tone.TABLE_HEADER) for header in headers]
    rule = [Cell(_RULE_CHARACTER * width, Tone.RULE) for width in widths]
    lines = [_line(row, widths, paint) for row in (head, rule, *cells)]
    return Table(lines, was_cut)


def _cells(row: Sequence[str | Cell], *, keep_lines: bool) -> list[Cell]:
    """The row's cells on one line each; ``keep_lines`` leaves the last one's own line
    breaks for the wrap."""
    cells: list[Cell] = []
    for column, value in enumerate(row):
        cell = value if isinstance(value, Cell) else Cell(value)
        keep = keep_lines and column == len(row) - 1
        text = cell.text.strip() if keep else one_line(cell.text)
        cells.append(replace(cell, text=text or ("" if cell.continues else EMPTY_MARK)))
    return cells


def _prose_width(headers: Sequence[str], rows: Sequence[Sequence[Cell]]) -> int:
    """What is left of the line for the last column after the others and their gaps."""
    others = [
        max([len(header), *(len(row[column].text) for row in rows)])
        for column, header in enumerate(headers[:-1])
    ]
    used = len(INDENT) + sum(others) + len(_GAP) * len(others)
    return max(COLUMNS - used, PROSE_MIN_COLUMNS)


def _cut_rows(rows: Sequence[list[Cell]], width: int) -> tuple[list[list[Cell]], bool]:
    shortened = [
        [*row[:-1], replace(row[-1], text=cut(row[-1].text, width))] for row in rows
    ]
    return shortened, any(len(row[-1].text) > width for row in rows)


def _wrapped_rows(rows: Sequence[list[Cell]], width: int) -> list[list[Cell]]:
    """Each row as one line per wrapped line of its last cell; the continuation lines
    leave the other columns blank."""
    lines: list[list[Cell]] = []
    for row in rows:
        first, *rest = _wrap(row[-1].text, width)
        lines.append([*row[:-1], replace(row[-1], text=first)])
        blank = [Cell("")] * (len(row) - 1)
        lines.extend([*blank, replace(row[-1], text=text)] for text in rest)
    return lines


def _wrap(text: str, width: int) -> list[str]:
    """Each line of ``text`` wrapped on its own; a blank line stays blank."""
    return [
        piece
        for line in text.splitlines()
        for piece in textwrap.wrap(line, width) or [""]
    ]


def _line(cells: Sequence[Cell], widths: Sequence[int], paint: Painter) -> str:
    parts: list[str] = []
    for cell, width in zip(cells, widths, strict=True):
        shown = cell.text if cell.tone is None else paint(cell.text, cell.tone)
        # Padded outside the color, so the end of the line can be stripped.
        parts.append(shown + " " * (width - len(cell.text)))
    return (INDENT + _GAP.join(parts)).rstrip()
