"""No code reads a program from the member row (slice 267).

``members.program_id`` is gone: which programs a member is in is in ``memberships``.
A raw statement naming the column would fail only when it runs, so this scan reads the
string constants of every Python file under ``src/`` and ``tests/``. Aliases are
resolved per file, because a clause can be its own constant.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final

import pytest
from ast_strings import string_constants

ROOT: Final = Path(__file__).parents[2]
SCANNED: Final = (ROOT / "src", ROOT / "tests")

#: The files that state or build a store from before migration 017.
EXEMPT: Final = re.compile(
    r"^tests/("
    r"store/schema_\d+\.py"
    r"|store/test_migrations\.py"
    r"|store/test_migration_\d+\.py"
    r"|store/test_no_program_on_members\.py"
    r"|scripts/test_update_live\.py"  # builds a schema-10 store
    r")$"
)

#: ``members.program_id``, however spelled.
QUALIFIED: Final = re.compile(r"\bmembers\.program_id\b", re.IGNORECASE)
#: An alias given to ``members``, with or without ``AS``.
ALIAS: Final = re.compile(
    r"\b(?:FROM|JOIN)\s+members\s+(?:AS\s+)?"
    r"(?!(?:WHERE|ON|JOIN|ORDER|GROUP|LEFT|INNER|CROSS|UNION|SET|LIMIT)\b)(\w+)",
    re.IGNORECASE,
)
#: ``program_id`` selected from ``members``: in the column list, or in its ``WHERE``.
#: The column list and the clause hold no parenthesis, so a sub-select over
#: ``memberships`` is not read as part of the outer statement.
SELECTED: Final = re.compile(
    r"\bSELECT\b[^()]*\bprogram_id\b[^()]*\bFROM\s+members\b"
    r"|\bFROM\s+members\s+WHERE\s+[^()]*\bprogram_id\b",
    re.IGNORECASE,
)
INSERTED: Final = re.compile(
    r"\bINSERT\s+INTO\s+members\s*\([^)]*\bprogram_id\b", re.IGNORECASE
)
UPDATED: Final = re.compile(
    r"\bUPDATE\s+members\s+SET\b[^()]*\bprogram_id\b", re.IGNORECASE
)


def _offences(texts: list[str]) -> list[str]:
    """The strings of one file that read or write a program on ``members``."""
    aliases = {alias for text in texts for alias in ALIAS.findall(text)}
    forms = [QUALIFIED, SELECTED, INSERTED, UPDATED]
    if aliases:
        names = "|".join(sorted(re.escape(alias) for alias in aliases))
        forms.append(re.compile(rf"\b(?:{names})\.program_id\b"))
    return [text for text in texts if any(form.search(text) for form in forms)]


def test_no_file_reads_or_writes_a_program_on_the_member_row() -> None:
    offenders: dict[str, list[str]] = {}
    for top in SCANNED:
        for path in sorted(top.rglob("*.py")):
            name = path.relative_to(ROOT).as_posix()
            if EXEMPT.match(name):
                continue
            if found := _offences(string_constants(path)):
                offenders[name] = found

    assert offenders == {}


@pytest.mark.parametrize(
    "texts",
    [
        ["SELECT members.program_id FROM questions"],
        ["SELECT program_id FROM members"],
        ["SELECT project_id, program_id FROM members WHERE name = ?"],
        ["SELECT project_id FROM members WHERE program_id = ?"],
        ["INSERT INTO members (project_id, program_id) VALUES (?, ?)"],
        ["UPDATE members SET program_id = ? WHERE project_id = ?"],
        ["SELECT 1 FROM questions JOIN members AS m ON 1", " AND m.program_id = ?"],
        ["SELECT 1 FROM members held WHERE held.program_id = ?"],
    ],
)
def test_each_forbidden_form_is_caught(texts: list[str]) -> None:
    assert _offences(texts)


@pytest.mark.parametrize(
    "text",
    [
        "SELECT program_id FROM memberships WHERE member_id = ?",
        "SELECT program_id FROM programs",
        "SELECT program_id, provider_id FROM dependency_pairs",
        "INSERT INTO memberships (member_id, program_id) VALUES (?, ?)",
        "SELECT project_id FROM members WHERE project_id IN "
        "(SELECT member_id FROM memberships WHERE program_id = ?)",
        "SELECT provider_id FROM dependency_pairs WHERE program_id = ? AND "
        "provider_id IN (SELECT project_id FROM members WHERE removed_at IS NULL)",
    ],
)
def test_a_statement_on_another_table_is_not_caught(text: str) -> None:
    assert not _offences([text])
