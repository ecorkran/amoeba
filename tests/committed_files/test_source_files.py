"""Cutting and selecting committed files: pure values, no repository (slice 143)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from purity import io_use

from amoeba.committed_files import source_files
from amoeba.committed_files.source_files import (
    PlanRow,
    cut_passages,
    match_rules_entry,
    parse_git_date,
    select_plan_files,
)

FIXED = datetime(2026, 3, 4, 5, 6, 7, 999_000, tzinfo=timezone(timedelta(hours=2)))


SOURCES = Path(__file__).parent / "fixtures" / "sources"


@pytest.mark.parametrize("fence", ["```", "~~~", "````"])
def test_a_heading_inside_a_code_fence_does_not_cut(fence: str) -> None:
    text = f"# Top\n{fence}\n# not a heading\n{fence}\nafter\n"

    assert cut_passages(text) == (text,)


def test_a_shorter_or_different_fence_does_not_close_a_fence() -> None:
    text = "# Top\n````\n```\n# inside\n~~~~\n````\n## Next\n"

    assert cut_passages(text) == (
        "# Top\n````\n```\n# inside\n~~~~\n````\n",
        "## Next\n",
    )


def test_a_level_four_heading_does_not_cut() -> None:
    text = "# Top\ntext\n#### Deep\nmore\n"

    assert cut_passages(text) == (text,)


def test_headings_of_levels_one_to_three_cut() -> None:
    text = "# One\na\n## Two\nb\n### Three\nc\n"

    assert cut_passages(text) == ("# One\na\n", "## Two\nb\n", "### Three\nc\n")


def test_front_matter_is_its_own_passage() -> None:
    text = "---\ndocType: x\n---\n\n# Title\nbody\n"

    assert cut_passages(text) == ("---\ndocType: x\n---\n\n", "# Title\nbody\n")


def test_a_file_without_headings_is_one_passage() -> None:
    assert cut_passages("plain\nrules\n") == ("plain\nrules\n",)


def test_an_empty_file_gives_no_passages() -> None:
    assert cut_passages("") == ()


def test_a_blank_preamble_is_dropped() -> None:
    assert cut_passages("\n  \n# Title\nbody\n") == ("# Title\nbody\n",)


@pytest.mark.parametrize(
    ("heading", "cuts"),
    [("   # Indented", True), ("    # Code block", False), ("#tag", False)],
)
def test_leading_spaces_and_a_missing_space_decide_whether_a_line_is_a_heading(
    heading: str, cuts: bool
) -> None:
    text = f"# Top\n{heading}\n"

    assert (len(cut_passages(text)) == 2) is cuts


def test_yaml_comments_inside_front_matter_are_not_headings() -> None:
    text = "---\n# a comment\ndocType: x\n---\n\n# Title\nbody\n"

    assert cut_passages(text) == (
        "---\n# a comment\ndocType: x\n---\n\n",
        "# Title\nbody\n",
    )


def test_a_leading_rule_line_without_a_closing_mark_is_not_front_matter() -> None:
    text = "---\n# Title\nbody\n"

    assert cut_passages(text) == ("---\n", "# Title\nbody\n")


def test_a_bare_hash_line_is_a_heading() -> None:
    assert cut_passages("# Top\n#\nx\n") == ("# Top\n", "#\nx\n")


def test_a_final_line_without_a_newline_is_kept() -> None:
    assert cut_passages("# A\n# B") == ("# A\n", "# B")


def test_crlf_text_survives_cutting() -> None:
    text = "# A\r\nbody\r\n## B\r\nmore\r\n"

    assert cut_passages(text) == ("# A\r\nbody\r\n", "## B\r\nmore\r\n")


def _fixture_files() -> list[Path]:
    return sorted(path for path in SOURCES.rglob("*") if path.is_file())


def test_the_fixture_directory_holds_the_frozen_files() -> None:
    assert len(_fixture_files()) == 9


@pytest.mark.parametrize("path", _fixture_files(), ids=lambda path: path.name)
def test_passages_of_a_real_file_join_back_to_it(path: Path) -> None:
    text = path.read_text()

    pieces = cut_passages(text)

    assert "".join(pieces) == text
    for piece in pieces[1:]:
        assert piece.lstrip(" ").startswith("#")


# Selection (D1, D10)

ROWS = (
    PlanRow("docs/arch", "{initiative}-arch.*.md", required=False),
    PlanRow("docs/slices", "{slice}-slice.*.md", required=True),
    PlanRow("docs/tasks", "{slice}-tasks.*.md", required=False),
)


@pytest.mark.parametrize(
    ("entry", "listing", "expected"),
    [
        ("CLAUDE.md", ["CLAUDE.md", "other.md"], ("CLAUDE.md",)),
        ("CLAUDE.md", ["other.md"], ()),
        ("rules/*.md", ["b.md", "a.md", "c.txt"], ("a.md", "b.md")),
        (
            "rules/py*on.md",
            ["python.md", "pyon.md", "pyton.txt"],
            ("pyon.md", "python.md"),
        ),
        ("rules/?.md", ["a.md", "?.md"], ("?.md",)),
        ("rules/[ab].md", ["a.md", "[ab].md"], ("[ab].md",)),
        ("a+b(1).md", ["a+b(1).md", "aab1.md"], ("a+b(1).md",)),
        ("a.md", ["aXmd"], ()),
    ],
)
def test_a_rules_entry_matches_by_its_last_segment_only(
    entry: str, listing: list[str], expected: tuple[str, ...]
) -> None:
    assert match_rules_entry(entry, listing) == expected


def test_plan_files_match_in_table_order_then_by_name() -> None:
    listings = {
        "docs/tasks": ["132-tasks.x-2.md", "132-tasks.x-1.md", "1320-tasks.y.md"],
        "docs/slices": ["132-slice.x.md", "133-slice.z.md"],
        "docs/arch": ["120-arch.a.md", "1200-arch.b.md"],
    }

    assert select_plan_files(ROWS, listings, 132, 120) == (
        "docs/arch/120-arch.a.md",
        "docs/slices/132-slice.x.md",
        "docs/tasks/132-tasks.x-1.md",
        "docs/tasks/132-tasks.x-2.md",
    )


def test_a_row_with_no_match_and_an_absent_directory_give_nothing() -> None:
    listings = {"docs/slices": ["132-slice.x.md"], "docs/tasks": ["99-tasks.x.md"]}

    assert select_plan_files(ROWS, listings, 132, 120) == (
        "docs/slices/132-slice.x.md",
    )


@pytest.mark.parametrize("text", ["", "  ", "not a date", "2026-03-04T05:06:07"])
def test_parse_git_date_gives_none_for_anything_unusable(text: str) -> None:
    assert parse_git_date(text) is None


def test_parse_git_date_reads_a_git_line() -> None:
    assert parse_git_date("2026-03-04T05:06:07+02:00\n") == FIXED.replace(microsecond=0)


def test_the_source_files_module_does_no_io() -> None:
    assert io_use(source_files) == []
