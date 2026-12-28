"""Committed files as values: their types, the plan table's rows, and cutting.

Pure: no file, process or store access. ``source_reads`` fetches the text; everything
that can be decided from values lives here, so it is tested without a repository.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Final

from amoeba.committed_files.rule_dedup import RuleDeduper
from amoeba.config.setting_types import GLOB_WILDCARD
from amoeba.store.answer_values import PassageKind

_FRONT_MATTER_MARK: Final = "---"
#: ATX heading of level 1-3: up to three leading spaces, 1-3 ``#``, then a blank or EOL.
_CUT_HEADING = re.compile(r"^ {0,3}#{1,3}(?:[ \t]|$)")
_FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_LINES = re.compile(r"[^\n]*\n|[^\n]+")


@dataclass(frozen=True)
class SourceFile:
    """One committed rules, plan or program file, read whole.

    ``path`` is the repo-relative path, or the program id for the member list.
    """

    path: str
    kind: PassageKind
    date: datetime
    text: str
    #: Program concept only: the project that holds the file.
    member: str | None


class SourcesProblemKind(StrEnum):
    TOO_LARGE = "sources_too_large"
    MISSING = "sources_missing"
    UNREADABLE = "sources_unreadable"


@dataclass(frozen=True)
class SourcesProblem:
    """Why a passage set could not be built; ``detail`` names the path or command."""

    kind: SourcesProblemKind
    detail: str


def unreadable(detail: str) -> SourcesProblem:
    """A ``sources_unreadable`` problem, the one every read failure becomes."""
    return SourcesProblem(SourcesProblemKind.UNREADABLE, detail)


def cut_passages(text: str) -> tuple[str, ...]:
    """Cut ``text`` before every level 1-3 heading outside a fenced code block.

    Text is never rewritten, so joining the passages gives back ``text``, except that
    a blank preamble (whitespace before the first heading) is dropped. Text before the
    first heading, front matter included, is its own passage. A file with no headings
    is one passage; empty text gives none.
    """
    passages: list[str] = []
    current: list[str] = []
    fence: str | None = None
    lines = _LINES.findall(text)
    front_matter_end = _front_matter_end(lines)
    for number, line in enumerate(lines):
        fence = fence_after(line, fence)
        in_front_matter = number <= front_matter_end
        if (
            not in_front_matter
            and fence is None
            and _CUT_HEADING.match(line)
            and current
        ):
            passages.append("".join(current))
            current = []
        current.append(line)
    if current:
        passages.append("".join(current))
    if passages and not passages[0].strip():
        passages.pop(0)
    return tuple(passages)


def file_pieces(deduper: RuleDeduper, source: SourceFile) -> tuple[str, ...]:
    """The passages one file contributes, after the duplicates earlier files hold.

    The single definition of "what a file adds": the size check in ``source_reads``
    and the numbering in ``answering.passages`` both call it, files in the same
    order, so the characters counted against the cap are the characters rendered.
    """
    return deduper.new_pieces(
        is_rule=source.kind is PassageKind.RULE, pieces=cut_passages(source.text)
    )


def _front_matter_end(lines: list[str]) -> int:
    """The index of the line closing a leading ``---`` block, or ``-1`` for none.

    Inside the block ``#`` lines are YAML comments, not headings. A file that opens
    with ``---`` but never closes it has no front matter (it is a rule).
    """
    if not lines or lines[0].strip() != _FRONT_MATTER_MARK:
        return -1
    for number, line in enumerate(lines[1:], start=1):
        if line.strip() == _FRONT_MATTER_MARK:
            return number
    return -1


def fence_after(line: str, fence: str | None) -> str | None:
    """The open fence marker once ``line`` is read; ``None`` outside a fence.

    A fence opens on three or more backticks or tildes and closes on a line holding at
    least as many of the same character and nothing else but blanks. A heading line is
    a heading only when this returns ``None`` for it, including a closing fence line.
    """
    opened = _FENCE_OPEN.match(line)
    if fence is None:
        return opened.group(1) if opened else None
    if opened and opened.group(1)[0] == fence[0] and len(opened.group(1)) >= len(fence):
        if not line.strip().strip(fence[0]):
            return None
    return fence


@dataclass(frozen=True)
class PlanRow:
    """One row of CF's document layout: where a plan file lives and what it is named.

    ``pattern`` may hold ``{initiative}``, ``{slice}`` and ``*``; the rest is literal.
    """

    directory: str
    pattern: str
    #: Finding no file for a required row is a problem; any other row may be empty.
    required: bool


def glob_matches(pattern: str, names: Sequence[str]) -> tuple[str, ...]:
    """The ``names`` that match ``pattern``, sorted. ``*`` is the only wildcard."""
    parts = pattern.split(GLOB_WILDCARD)
    expression = ".*".join(re.escape(part) for part in parts)
    return tuple(sorted(name for name in names if re.fullmatch(expression, name)))


def match_rules_entry(entry: str, listing: Sequence[str]) -> tuple[str, ...]:
    """The files in the entry's parent directory that the entry names.

    Only the entry's last path segment is compared, against each listed name; the
    parent directory is the caller's concern (it produced ``listing``).
    """
    return glob_matches(entry.rsplit("/", 1)[-1], listing)


def select_plan_files(
    rows: Sequence[PlanRow],
    listings: Mapping[str, Sequence[str]],
    slice_index: int,
    initiative_index: int,
) -> tuple[str, ...]:
    """Repo-relative plan file paths: table order, then file name within a row.

    A directory with no listing matches nothing.
    """
    paths: list[str] = []
    for row in rows:
        pattern = row.pattern.replace("{slice}", str(slice_index)).replace(
            "{initiative}", str(initiative_index)
        )
        names = glob_matches(pattern, listings.get(row.directory, ()))
        paths.extend(f"{row.directory}/{name}" for name in names)
    return tuple(paths)


def parse_git_date(text: str) -> datetime | None:
    """A git ISO 8601 date, or ``None`` when empty, unparseable or without an offset.

    The caller turns ``None`` into ``sources_unreadable``; there is no fallback date.
    """
    try:
        moment = datetime.fromisoformat(text.strip())
    except ValueError:
        return None
    return moment if moment.tzinfo is not None else None
