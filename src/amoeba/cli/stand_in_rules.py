"""The rules files and session memory the ``stand-in`` hook puts in its prompt, read
from the disk."""

from __future__ import annotations

from pathlib import Path

from amoeba.operations.stand_in import StandInError
from amoeba.operations.stand_in_files import memory_text, rules_text


def _on_disk(path: Path) -> str | None:
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        # Judging without it could miss a rule that forbids the decision.
        raise StandInError(f"{path} is not UTF-8 text") from error


def gather_rules(cwd: Path) -> str:
    """The global CLAUDE.md, then every rules file from ``cwd`` up to the home.

    Raises:
        StandInError: One of them is not UTF-8 text.
    """
    return rules_text(cwd, _on_disk)


def gather_memory(cwd: Path) -> str:
    """The session's auto-memory files for this working directory.

    Raises:
        StandInError: One of them is not UTF-8 text.
    """
    return memory_text(cwd, _on_disk)
