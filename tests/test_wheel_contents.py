"""The built wheel ships the store's migrations, the hub config example, the page and
the ``amoeba`` entry point; a build with no page fails and says how to make one."""

from __future__ import annotations

import zipfile
from pathlib import Path

from wheel_copy import build_all, copy_tracked_files

from amoeba.hub.view_page import BUILD_COMMAND

BASELINE_MIGRATION = "amoeba/store/schema/001_baseline.sql"
STARTER_CONFIG = "amoeba/config/starter_config.yaml"
STAND_IN_INSTRUCTIONS = (
    "amoeba/operations/asked_for_work.md",
    "amoeba/operations/check_instructions.md",
    "amoeba/operations/mandate_give.md",
    "amoeba/operations/mandate_instructions.md",
    "amoeba/operations/mandate_read.md",
    "amoeba/operations/rewrite_instructions.md",
    "amoeba/operations/stand_in_instructions.md",
)
ENTRY_POINT = "amoeba = amoeba.cli.main:main"
HUB_CONFIG_EXAMPLE = "amoeba/hub/hub.yaml.example"
HUB_TEMPLATES = ("amoeba/hub/hub.Dockerfile", "amoeba/hub/hub.compose.yaml")
PAGE_FILES = ("amoeba/hub/page/index.html", "amoeba/hub/page/assets/stand-in.js")


def test_wheel_contains_the_baseline_migration_and_the_entry_point(
    built_wheel: Path,
) -> None:
    with zipfile.ZipFile(built_wheel) as wheel:
        names = wheel.namelist()
        entry_points = next(
            wheel.read(name).decode("utf-8")
            for name in names
            if name.endswith("entry_points.txt")
        )
    assert BASELINE_MIGRATION in names
    assert STARTER_CONFIG in names
    assert set(STAND_IN_INSTRUCTIONS) <= set(names)
    assert ENTRY_POINT in entry_points
    assert "amoeba-start-gate" not in entry_points
    assert HUB_CONFIG_EXAMPLE in names
    assert set(HUB_TEMPLATES) <= set(names)


def test_the_wheel_has_no_development_command(built_wheel: Path) -> None:
    with zipfile.ZipFile(built_wheel) as wheel:
        assert not [name for name in wheel.namelist() if name.startswith("replay/")]


def test_wheel_made_from_the_source_archive_ships_the_page(built_wheel: Path) -> None:
    with zipfile.ZipFile(built_wheel) as wheel:
        names = set(wheel.namelist())
    assert set(PAGE_FILES) <= names


def test_a_build_with_no_page_fails_and_names_the_command(tmp_path: Path) -> None:
    tree = copy_tracked_files(tmp_path)
    assert not (tree / "src/amoeba/hub/page").exists()

    built = build_all(tree, tmp_path / "out")

    assert built.returncode != 0
    assert BUILD_COMMAND in built.stderr
    assert not list((tmp_path / "out").glob("*.whl"))
