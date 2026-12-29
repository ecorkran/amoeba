"""The rules files and the session memory in the stand-in's prompt (slice 321, D3).

Which files, in which order and under which headings is decided here, once. How a file
is read is the caller's: the hook reads the disk, and the replay reads each file as it
stood at a past time.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path
from typing import Final

from amoeba.config.home import claude_home, user_home

#: The rules files of one directory, in the order the prompt has them.
RULE_FILE_NAMES: Final = ("CLAUDE.md", "AGENTS.md")
#: Claude Code's index of a directory's memory files: shown first.
MEMORY_INDEX_NAME: Final = "MEMORY.md"

#: Gives a file's text, or ``None`` when it is not there.
type FileReader = Callable[[Path], str | None]


def global_rules_path() -> Path:
    """The user's own rules file, which every session has."""
    return claude_home() / RULE_FILE_NAMES[0]


def rules_paths(cwd: Path) -> list[Path]:
    """Where a rules file may be: the global one, then ``cwd`` and up to the home."""
    home = user_home()
    paths = [global_rules_path()]
    for directory in (cwd, *cwd.parents):
        paths.extend(directory / name for name in RULE_FILE_NAMES)
        if directory == home:
            break
    return paths


def rules_text(cwd: Path, read: FileReader) -> str:
    """The rules a session in ``cwd`` works by, each file under its path. One that is
    empty is left out."""
    read_files = ((path, read(path)) for path in rules_paths(cwd))
    return "\n\n".join(f"--- {path} ---\n{text}" for path, text in read_files if text)


#: The heading ``rules_text`` gives a file, with the first character of its text.
_RULES_HEADING: Final = re.compile(r"^--- (.+) ---\n(?=.)", re.MULTILINE | re.DOTALL)


def rules_paths_in(text: str) -> frozenset[str]:
    """The paths of the files that ``text``, the beginning of a ``rules_text``, shows
    something of."""
    return frozenset(_RULES_HEADING.findall(text))


def memory_directory(cwd: Path) -> Path:
    """Where Claude Code keeps the memory files of sessions in ``cwd``."""
    return claude_home() / "projects" / str(cwd).replace("/", "-") / "memory"


def memory_text(cwd: Path, read: FileReader) -> str:
    """The memory files of ``cwd``, the index first, each under its name."""
    directory = memory_directory(cwd)
    if not directory.is_dir():
        return ""
    paths = sorted(
        directory.glob("*.md"), key=lambda path: path.name != MEMORY_INDEX_NAME
    )
    read_files = ((path, read(path)) for path in paths)
    return "\n\n".join(
        f"--- {path.name} ---\n{text}" for path, text in read_files if text is not None
    )
