"""The old hub set-up is gone and nothing still names it (slice 265, D6)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).parents[1]
SEARCHED = ("src", "tests", "scripts", "docker", "README.md", "docs")
OLD_NAMES = ("hub_setup", "compose.example")
DELETED = ("scripts/hub_setup.py", "docker/compose.example.yaml")


def _texts() -> Iterator[tuple[Path, str]]:
    for name in SEARCHED:
        top = ROOT / name
        paths = [top] if top.is_file() else sorted(top.rglob("*"))
        for path in paths:
            if path == Path(__file__) or "__pycache__" in path.parts:
                continue
            if not path.is_file():
                continue
            try:
                yield path, path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                # Not a text file, so it names nothing.
                continue


def test_nothing_names_the_old_script_or_the_compose_example() -> None:
    found = [
        f"{path.relative_to(ROOT)}: {old}"
        for path, text in _texts()
        for old in OLD_NAMES
        if old in text
    ]

    assert found == []


def test_the_deleted_files_stay_deleted() -> None:
    assert [name for name in DELETED if (ROOT / name).exists()] == []
