"""The rules files and session memory the ``stand-in`` hook puts in its prompt."""

from __future__ import annotations

from pathlib import Path
from typing import Final

from amoeba.config.home import claude_home, user_home

RULE_FILE_NAMES: Final = ("CLAUDE.md", "AGENTS.md")


def _read_if_file(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def gather_rules(cwd: Path) -> str:
    """The global CLAUDE.md, then every rules file from ``cwd`` up to the home."""
    home = user_home()
    parts: list[str] = []
    global_rules = _read_if_file(claude_home() / "CLAUDE.md")
    if global_rules:
        parts.append(f"--- {claude_home() / 'CLAUDE.md'} ---\n{global_rules}")
    for directory in (cwd, *cwd.parents):
        for name in RULE_FILE_NAMES:
            text = _read_if_file(directory / name)
            if text:
                parts.append(f"--- {directory / name} ---\n{text}")
        if directory == home:
            break
    return "\n\n".join(parts)


def gather_memory(cwd: Path) -> str:
    """The session's auto-memory files for this working directory."""
    slug = str(cwd).replace("/", "-")
    memory_dir = claude_home() / "projects" / slug / "memory"
    if not memory_dir.is_dir():
        return ""
    files = sorted(memory_dir.glob("*.md"), key=lambda path: path.name != "MEMORY.md")
    return "\n\n".join(
        f"--- {path.name} ---\n{path.read_text('utf-8')}" for path in files
    )
