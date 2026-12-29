"""The text of ``list programs``, ``list members``, ``list dependencies`` (229 D3) and
``list standing`` (230 D4): a title naming what is covered, then one table (269 D2, D3).

An empty view prints its ``No ...`` line alone. The members table shows what a person
reads often; ids, origins, allow and deny keys, wake commands and other machines' paths
are in ``-j``, and a line under the table says so.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Final

from amoeba.cli.render.commands import (
    MEMBERS_JSON_COMMAND,
    STANDING_JSON_COMMAND,
    name_member_command,
)
from amoeba.cli.render.standing import reach_text
from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.table import short_path, table
from amoeba.cli.render.text import (
    NONE,
    TIME_FORMAT,
    indented,
    rules_text,
    scope_text,
    section_title,
)
from amoeba.operations.list_registry import (
    DependenciesView,
    MemberRow,
    MembersView,
    ProgramsView,
    StandingRow,
    StandingView,
)
from amoeba.store.vocabulary import RulesFrom

NO_PROGRAMS: Final = "No programs."
NO_MEMBERS: Final = "No members."
NO_DEPENDENCIES: Final = "No dependencies."
NO_STANDING: Final = "No standing answers."

PROGRAMS_TITLE: Final = "Programs"
MEMBERS_TITLE: Final = "Members"
DEPENDENCIES_TITLE: Final = "Dependencies"
STANDING_TITLE: Final = "Standing answers"

PROGRAMS_HEADERS: Final = ("Program", "Members", "Concept")
MEMBERS_HEADERS: Final = ("Member", "Programs", "Rules", "Machines", "Path")
DEPENDENCIES_HEADERS: Final = ("Provider", "Consumer", "Consumed")
#: Added to them when the rows are in more than one program (267 D7).
DEPENDENCY_PROGRAM_HEADER: Final = "Program"
STANDING_HEADERS: Final = ("#", "Reach", "Given")
WITHDRAWN_HEADER: Final = "Withdrawn"
TEXT_HEADER: Final = "Text"

#: After the name of the member ``list`` was run in.
HERE_MARK: Final = "(here)"
DEFAULT_RULES_NOTE: Final = "Default rules"
NAMED_BY_ID_NOTE: Final = "A member is named by its id; to name it"
MEMBERS_IN_JSON_NOTE: Final = (
    f"Ids, origins, wake commands and every checkout: {MEMBERS_JSON_COMMAND}"
)
WITHDRAW_REASONS_NOTE: Final = f"Withdraw reasons: {STANDING_JSON_COMMAND}"


def render_programs(
    view: ProgramsView, *, program: str | None, paint: Painter = PLAIN
) -> str:
    """``program`` is the ``--program`` the view was asked for, if any."""
    if not view.programs:
        return NO_PROGRAMS + "\n"
    rows: list[list[str]] = []
    for row in view.programs:
        members = ", ".join(_end(row.names.get(each), each) for each in row.members)
        concept = ""
        if row.concept is not None:
            member = row.concept.member
            concept = f"{_end(row.names.get(member), member)} ({row.concept.path})"
        rows.append([row.program, members, concept])
    title = _title(PROGRAMS_TITLE, program, paint)
    return _text([title, *table(PROGRAMS_HEADERS, rows, paint).lines])


def render_members(
    view: MembersView, *, program: str | None, home: Path, paint: Painter = PLAIN
) -> str:
    return _text(members_lines(view.members, program=program, home=home, paint=paint))


def members_lines(
    members: Sequence[MemberRow],
    *,
    program: str | None,
    home: Path,
    paint: Painter,
    here: str | None = None,
) -> list[str]:
    """The ``Members`` title, table and the lines under it, or ``No members.`` alone.

    ``home`` is this machine's home directory: a row's path is this machine's checkout.
    ``here`` is the id of the member the command was run in, whose row is marked.
    """
    if not members:
        return [NO_MEMBERS]
    rows = [
        [
            row.name if row.project_id != here else f"{row.name} {HERE_MARK}",
            ", ".join(row.programs),
            _rules(row),
            ", ".join(dict.fromkeys(each.machine for each in row.checkouts)),
            "" if row.path is None else short_path(row.path, home),
        ]
        for row in members
    ]
    return [
        _title(MEMBERS_TITLE, program, paint),
        *table(MEMBERS_HEADERS, rows, paint).lines,
        *(indented(note) for note in _members_notes(members)),
    ]


def _rules(row: MemberRow) -> str:
    """``default``, the named entries, or ``none``."""
    default = row.rules_from is RulesFrom.CONFIG_DEFAULT
    # The default entries are named once, under the table.
    return rules_text(None if default else row.rules_paths, default=default)


def _members_notes(members: Sequence[MemberRow]) -> list[str]:
    notes: list[str] = []
    defaulted = [row for row in members if row.rules_from is RulesFrom.CONFIG_DEFAULT]
    if defaulted:
        # Every default row holds the same entries: the config's.
        entries = ", ".join(defaulted[0].rules_paths) or NONE
        notes.append(f"{DEFAULT_RULES_NOTE}: {entries}")
    notes.extend(
        f"{NAMED_BY_ID_NOTE}: {name_member_command(row.project_id)}"
        for row in members
        if row.name == row.project_id
    )
    notes.append(MEMBERS_IN_JSON_NOTE)
    return notes


def render_dependencies(
    view: DependenciesView, *, program: str | None, paint: Painter = PLAIN
) -> str:
    if not view.dependencies:
        return NO_DEPENDENCIES + "\n"
    several = len({row.program for row in view.dependencies}) > 1
    rows = [
        [
            _end(row.provider_name, row.provider_id),
            _end(row.consumer_name, row.consumer_id),
            row.consumed.value,
            *([row.program] if several else []),
        ]
        for row in view.dependencies
    ]
    headers = [
        *DEPENDENCIES_HEADERS,
        *([DEPENDENCY_PROGRAM_HEADER] if several else []),
    ]
    title = _title(DEPENDENCIES_TITLE, program, paint)
    return _text([title, *table(headers, rows, paint).lines])


def render_standing_view(
    view: StandingView, *, show_all: bool, paint: Painter = PLAIN
) -> str:
    """One row per standing answer, newest first; the text is wrapped, never cut.

    ``show_all`` adds the column that says when a row was withdrawn. The view takes no
    ``--program``, so it covers every program.
    """
    if not view.standing:
        return NO_STANDING + "\n"
    withdrawn_header = [WITHDRAWN_HEADER] if show_all else []
    headers = [*STANDING_HEADERS, *withdrawn_header, TEXT_HEADER]
    rows = [_standing_row(row, show_all=show_all) for row in view.standing]
    lines = [
        _title(STANDING_TITLE, None, paint),
        *table(headers, rows, paint, wrap_last=True).lines,
    ]
    if any(row.withdrawn_at is not None for row in view.standing):
        lines.append(indented(WITHDRAW_REASONS_NOTE))
    return _text(lines)


def _standing_row(row: StandingRow, *, show_all: bool) -> list[str]:
    member = None if row.member is None else _end(row.member_name, row.member)
    cells = [
        str(row.standing_id),
        reach_text(row.reach, row.program, member),
        row.given_at.strftime(TIME_FORMAT),
    ]
    if show_all:
        withdrawn = row.withdrawn_at
        cells.append("" if withdrawn is None else withdrawn.strftime(TIME_FORMAT))
    return [*cells, row.text]


def _title(heading: str, program: str | None, paint: Painter) -> str:
    return paint(section_title(heading, scope_text(program)), Tone.HEADING)


def _text(lines: Sequence[str]) -> str:
    return "\n".join(lines) + "\n"


def _end(name: str | None, project_id: str) -> str:
    """The name; a reach with no member name (a program row) prints the id."""
    return name if name is not None else project_id
