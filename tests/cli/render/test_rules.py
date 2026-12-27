"""The text of ``list rules`` (slice 385): a line for every state."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from amoeba.cli.render.registry import NO_MEMBERS
from amoeba.cli.render.rules import (
    COMMITTED_NOTE,
    NO_CHECKOUT_TEXT,
    NO_RULES_TEXT,
    NOT_REPORTED_TEXT,
    PATHS_IN_JSON_NOTE,
    RULES_HEADERS,
    render_rules,
)
from amoeba.operations.list_rules import RulesRow, RulesState, RulesView
from amoeba.operations.rules_document import RulesFile

NOW = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)
REASON = "rules entry 'RULES.md' matches no file"
LONG_PATH = "docs/" + "a-very-long-directory-name/" * 5 + "rules.md"


def _row(state: RulesState, **more: object) -> RulesRow:
    fields: dict[str, object] = {
        "state": state,
        "member_id": "id-core",
        "member_name": "core",
        "machine": "desktop",
        "checkout_id": 1,
        "path": "/work/core",
    }
    return RulesRow.model_validate({**fields, **more})


def _listed(*paths: str) -> RulesRow:
    files = [
        RulesFile(path=path, chars=23378, changed_at="2026-10-02T01:30:00+02:00")
        for path in paths
    ]
    return _row(
        RulesState.LISTED,
        target="main",
        commit="4f0c21e8b0c1",
        reported_at=NOW - timedelta(minutes=2),
        files=files,
    )


def _text(*rows: RulesRow, program: str | None = None) -> str:
    return render_rules(RulesView(rules=rows), program=program, now=NOW)


def _table(*rows: RulesRow) -> list[str]:
    """The lines of the table's body."""
    _, header, _, *rest = _text(*rows).splitlines()
    assert header.split() == list(RULES_HEADERS)
    return rest[: rest.index(f"  {COMMITTED_NOTE}")]


def test_each_file_is_a_line_and_the_checkout_is_on_the_first_only() -> None:
    first, second = _table(_listed("CLAUDE.md", LONG_PATH))

    assert first.split() == [
        "core",
        "desktop",
        "main",
        "4f0c21e",
        "23,378",
        "2026-10-01",
        "23:30",
        "CLAUDE.md",
    ]
    assert second.split() == ["23,378", "2026-10-01", "23:30", LONG_PATH]
    assert second.index("23,378") == first.index("23,378")


#: A row of each state, and what stands at the end of its line.
WORDS = {
    RulesState.NO_CHECKOUT: (
        _row(RulesState.NO_CHECKOUT, machine=None, checkout_id=None, path=None),
        NO_CHECKOUT_TEXT,
    ),
    RulesState.NO_RULES: (_row(RulesState.NO_RULES), NO_RULES_TEXT),
    RulesState.NOT_REPORTED: (_row(RulesState.NOT_REPORTED), NOT_REPORTED_TEXT),
    RulesState.UNREADABLE: (_row(RulesState.UNREADABLE, problem=REASON), REASON),
    RulesState.LISTED: (_listed("CLAUDE.md"), "CLAUDE.md"),
}


@pytest.mark.parametrize("state", RulesState)
def test_every_state_has_a_line(state: RulesState) -> None:
    row, words = WORDS[state]

    (line,) = _table(row)

    assert line.split()[0] == "core"
    assert line.endswith(words)


def test_the_notes_say_what_the_files_are_and_how_old_each_report_is() -> None:
    text = _text(
        _listed("CLAUDE.md"),
        _row(RulesState.NOT_REPORTED, checkout_id=2),
        _row(RulesState.NOT_REPORTED, machine="laptop", checkout_id=3),
    )

    assert text.splitlines()[-4:] == [
        f"  {COMMITTED_NOTE}",
        "  desktop: reported 2m ago",
        "  laptop: has reported none of these yet",
        f"  {PATHS_IN_JSON_NOTE}",
    ]


def test_the_title_names_what_is_covered() -> None:
    assert _text(_listed("a.md")).startswith("Rules files: every program\n")
    narrowed = _text(_listed("a.md"), program="zoo")
    assert narrowed.startswith("Rules files: program zoo\n")


def test_no_rows_is_no_members() -> None:
    assert _text() == NO_MEMBERS + "\n"


def test_control_characters_of_a_path_or_a_reason_are_written_out() -> None:
    text = _text(
        _listed("bad\x1b[2J.md"), _row(RulesState.UNREADABLE, problem="no \x1b[31mred")
    )

    assert "\x1b" not in text
    assert "bad\\x1b[2J.md" in text
    assert "no \\x1b[31mred" in text
