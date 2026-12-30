"""Which rules and memory files the stand-in's prompt holds, and in which order."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from amoeba.operations.stand_in_files import (
    memory_directory,
    memory_text,
    rules_paths_in,
    rules_text,
)


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("HOME", str(tmp_path))
    return tmp_path


def _reader(texts: dict[Path, str]) -> Callable[[Path], str | None]:
    return texts.get


def _headings(text: str) -> list[str]:
    return [line[4:-4] for line in text.splitlines() if line.startswith("--- ")]


def test_the_rules_go_from_the_global_file_and_the_directory_up_to_the_home(
    home: Path,
) -> None:
    cwd = home / "source" / "repo"
    expected = [
        home / ".claude" / "CLAUDE.md",
        cwd / "CLAUDE.md",
        cwd / "AGENTS.md",
        home / "source" / "CLAUDE.md",
        home / "AGENTS.md",
    ]
    above = home.parent / "CLAUDE.md"

    text = rules_text(cwd, _reader({path: "a rule" for path in (*expected, above)}))

    assert _headings(text) == [str(path) for path in expected]


def test_a_rules_file_that_is_empty_or_not_there_is_left_out(home: Path) -> None:
    text = rules_text(home, _reader({home / "CLAUDE.md": "", home / "AGENTS.md": "x"}))

    assert text == f"--- {home / 'AGENTS.md'} ---\nx"


def test_each_file_that_is_shown_is_found_by_its_path(home: Path) -> None:
    texts = {
        home / ".claude" / "CLAUDE.md": "Commit often.\n\nPush never.\n",
        home / "CLAUDE.md": "\nA rule after an empty line.",
        home / "AGENTS.md": "Be brief.",
    }

    text = rules_text(home, _reader(texts))

    assert rules_paths_in(text) == {str(path) for path in texts}
    # The last one's heading alone shows nothing of it.
    assert len(rules_paths_in(text.removesuffix("Be brief."))) == 2


def test_the_readers_text_is_used_and_not_the_disks(home: Path) -> None:
    (home / "CLAUDE.md").write_text("today's rule")

    text = rules_text(home, _reader({home / "CLAUDE.md": "the rule of then"}))

    assert "the rule of then" in text
    assert "today's rule" not in text


def test_the_memory_index_comes_first_and_an_empty_file_keeps_its_heading(
    home: Path,
) -> None:
    directory = memory_directory(home / "repo")
    directory.mkdir(parents=True)
    texts = {directory / "MEMORY.md": "the index", directory / "A.md": ""}
    for path in (*texts, directory / "gone.md"):
        path.write_text("on the disk")

    text = memory_text(home / "repo", _reader(texts))

    assert text == "--- MEMORY.md ---\nthe index\n\n--- A.md ---\n"


def test_a_directory_with_no_memory_has_no_text(home: Path) -> None:
    assert memory_text(home, _reader({})) == ""
