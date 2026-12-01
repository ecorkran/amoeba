"""The one table renderer (slice 269, D1)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.table import Cell, short_path, table
from amoeba.cli.render.text import COLUMNS, ELLIPSIS

ESCAPE = re.compile(r"\x1b\[[0-9;]*m")
HOME = Path("/home/pm")
SUBJECT = "Add the settled price column to the daily bars export " * 3


def test_header_rule_and_gaps_are_laid_out_like_cf() -> None:
    made = table(
        ("Member", "Up", "Directory"),
        [("squadron", "12h 10m", "~/s"), ("amoeba", "1h", "~/source/amoeba")],
        PLAIN,
    )

    assert made.lines == [
        "  Member    Up       Directory",
        "  ────────  ───────  ───────────────",
        "  squadron  12h 10m  ~/s",
        "  amoeba    1h       ~/source/amoeba",
    ]
    assert not made.was_cut


def test_no_line_has_trailing_spaces() -> None:
    made = table(("A long header", "B"), [("x", ""), ("", "y")], PLAIN)

    assert all(line == line.rstrip() for line in made.lines)


def test_an_empty_cell_prints_a_dash() -> None:
    made = table(("Member", "Path"), [("squadron", "")], PLAIN)

    assert made.lines[-1] == "  squadron  —"


def test_a_path_column_is_never_cut() -> None:
    path = "/srv/" + "deep/" * 40

    made = table(("Member", "Path"), [("squadron", path)], PLAIN)

    assert made.lines[-1].endswith(path)
    assert not made.was_cut


@pytest.mark.parametrize(
    ("path", "shown"),
    [
        ("/home/pm/source/amoeba", "~/source/amoeba"),
        ("/home/pm", "~"),
        ("/home/pmx/source", "/home/pmx/source"),
        ("/srv/amoeba", "/srv/amoeba"),
    ],
)
def test_a_path_under_the_home_directory_starts_with_a_tilde(
    path: str, shown: str
) -> None:
    assert short_path(path, HOME) == shown


def test_only_the_calling_machines_path_is_shortened() -> None:
    path = "/home/pm/source/amoeba"

    made = table(
        ("Machine", "Directory"),
        [("local", short_path(path, HOME)), ("beta", path)],
        PLAIN,
    )

    assert made.lines[2:] == [
        "  local    ~/source/amoeba",
        f"  beta     {path}",
    ]


def test_a_long_prose_cell_is_cut_to_the_line_and_reported() -> None:
    made = table(
        ("Member", "Subject"),
        [("squadron", SUBJECT), ("amoeba", "short")],
        PLAIN,
        prose_last=True,
    )

    assert made.was_cut
    assert made.lines[2].endswith(ELLIPSIS)
    assert len(made.lines[2]) == COLUMNS
    assert all(len(line) <= COLUMNS for line in made.lines)


def test_short_prose_is_not_reported_as_cut() -> None:
    made = table(
        ("Member", "Subject"), [("amoeba", "two\nlines")], PLAIN, prose_last=True
    )

    assert made.lines[-1] == "  amoeba  two lines"
    assert not made.was_cut


def test_prose_keeps_its_least_width_beside_wide_columns() -> None:
    wide = "x" * COLUMNS

    made = table(("Id", "Detail"), [(wide, SUBJECT)], PLAIN, prose_last=True)

    detail = made.lines[-1].removeprefix(f"  {wide}  ")
    assert len(detail) <= 20 and detail.endswith(ELLIPSIS)


def test_wrapped_prose_is_printed_whole_from_its_column() -> None:
    text = ("word " * 60).strip()
    assert len(text) >= 299

    made = table(("#", "Text"), [("1", text), ("2", "next")], PLAIN, wrap_last=True)

    body = made.lines[2:]
    column = body[0].index("word")
    continued = body[1:-1]
    assert continued
    assert all(line[:column] == " " * column for line in continued)
    assert all(line[column] != " " for line in continued)
    assert all(len(line) <= COLUMNS for line in made.lines)
    assert " ".join(line[column:] for line in body[:-1]) == text
    assert body[-1] == "  2  next"
    assert not made.was_cut


def test_wrapped_prose_keeps_its_own_line_breaks() -> None:
    made = table(("#", "Text"), [("1", "first\n\nthird")], PLAIN, wrap_last=True)

    assert made.lines[2:] == ["  1  first", "", "     third"]


def test_color_removed_gives_the_plain_table() -> None:
    headers = ("Member", "Push", "Subject")
    rows = [
        ("squadron", Cell("✓ confirmed", Tone.OK), SUBJECT),
        ("amoeba", Cell("○ unconfirmed"), Cell("late", Tone.ATTENTION)),
    ]

    painted = table(headers, rows, Painter(enabled=True), prose_last=True)
    plain = table(headers, rows, PLAIN, prose_last=True)

    assert painted.lines != plain.lines
    assert [ESCAPE.sub("", line) for line in painted.lines] == plain.lines
    assert f"\x1b[{Tone.TABLE_HEADER}mMember\x1b[0m" in painted.lines[0]
    assert painted.lines[1].startswith(f"  \x1b[{Tone.RULE}m──")
