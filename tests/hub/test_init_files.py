"""The generated hub files and the compose reader (slice 265, D1, D2)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
import yaml

from amoeba.hub.init_files import (
    GENERATED_HEADER,
    ComposeFileError,
    backups_source,
    dockerfile_text,
    dockerignore_text,
    render_compose,
)

#: The compose file as the old set-up script copied it.
SCRIPT_MADE = (
    Path(__file__).parent / "fixtures" / "script_made_compose.yaml"
).read_text(encoding="utf-8")
COMPOSE_PATH = Path("/somewhere/compose.yaml")
SCRIPT_BACKUPS_LINE = "~/amoeba-hub/backups:/backups"
VERSION = "1.2.3"
CONFIG_TARGET = "/home/amoeba/.config/amoeba"
STATE_TARGET = "/home/amoeba/.local/state/amoeba"


def _rendered(
    published: int = 8443, port: int = 8443, source: str = "/mnt/disk/backups"
) -> str:
    return render_compose(VERSION, published, port, source, "/backups", 501, 20)


def _hub(text: str) -> dict[str, Any]:
    document = yaml.safe_load(text)
    assert list(document["services"]) == ["hub"]
    assert document["name"] == "amoeba"
    return document["services"]["hub"]


def test_the_scripts_file_keeps_its_backups_source_as_written() -> None:
    source = backups_source(COMPOSE_PATH, SCRIPT_MADE, "/backups")

    assert source == "~/amoeba-hub/backups"


@pytest.mark.parametrize(
    "line", ["/mnt/disk/backups:/backups", "/mnt/disk/backups:/backups:rw"]
)
def test_a_moved_backups_line_keeps_its_path(line: str) -> None:
    text = SCRIPT_MADE.replace(SCRIPT_BACKUPS_LINE, line)

    assert backups_source(COMPOSE_PATH, text, "/backups") == "/mnt/disk/backups"


def test_no_mount_at_the_backup_dir_is_none() -> None:
    assert backups_source(COMPOSE_PATH, SCRIPT_MADE, "/elsewhere") is None


def test_with_no_backup_dir_no_mount_matches() -> None:
    text = SCRIPT_MADE.replace(SCRIPT_BACKUPS_LINE, "/mnt/disk:.")

    assert backups_source(COMPOSE_PATH, text, None) is None


@pytest.mark.parametrize(
    "text",
    [
        "services: [",
        "name: amoeba\n",
        "services:\n  other: {}\n",
        SCRIPT_MADE.replace(
            f"- {SCRIPT_BACKUPS_LINE}",
            "- type: bind\n        source: /mnt\n        target: /backups",
        ),
        SCRIPT_MADE.replace(SCRIPT_BACKUPS_LINE, "named-volume:/backups"),
        SCRIPT_MADE.replace(SCRIPT_BACKUPS_LINE, "${BACKUPS}:/backups"),
        SCRIPT_MADE.replace(SCRIPT_BACKUPS_LINE, "/backups"),
    ],
)
def test_a_file_that_cannot_be_read_is_an_error_naming_it(text: str) -> None:
    with pytest.raises(ComposeFileError, match=re.escape(str(COMPOSE_PATH))):
        backups_source(COMPOSE_PATH, text, "/backups")


@pytest.mark.parametrize(
    "source", ["/mnt/disk/backups", '/mnt/a disk/with $ and "quotes"']
)
def test_a_rendered_source_reads_back_as_given(source: str) -> None:
    text = _rendered(source=source)

    assert backups_source(COMPOSE_PATH, text, "/backups") == source


@pytest.mark.parametrize("published", [8443, 18443])
def test_the_rendered_compose_says_what_the_hub_runs(published: int) -> None:
    text = _rendered(published=published)

    hub = _hub(text)

    assert hub["ports"] == [f"{published}:8443"]
    assert hub["volumes"] == [
        f"./config:{CONFIG_TARGET}",
        f"./state:{STATE_TARGET}",
        "/mnt/disk/backups:/backups",
    ]
    assert hub["user"] == "501:20"
    assert hub["environment"] == {"HOME": "/home/amoeba"}
    assert hub["restart"] == "always"
    assert hub["image"] == "amoeba-hub"
    assert hub["build"] == {
        "context": ".",
        "dockerfile": "Dockerfile",
        "args": {"AMOEBA_VERSION": VERSION},
    }
    assert "command" not in hub


def test_the_compose_comment_gives_the_restore_commands_only() -> None:
    text = _rendered()

    assert text.startswith(GENERATED_HEADER)
    assert "docker compose stop" in text
    assert "docker compose run --rm --service-ports hub --from-backup" in text
    assert "--from-backup" not in json.dumps(yaml.safe_load(text))


def test_the_dockerfile_installs_the_release_and_copies_nothing() -> None:
    text = dockerfile_text()
    lines = text.splitlines()
    entry = next(line for line in lines if line.startswith("ENTRYPOINT "))

    assert text.startswith(GENERATED_HEADER)
    assert "FROM python:3.13-slim" in lines
    assert "ARG AMOEBA_VERSION" in lines
    assert json.loads(entry.removeprefix("ENTRYPOINT ")) == ["amoeba", "hub", "serve"]
    assert "pip install amoeba-ai==${AMOEBA_VERSION}" in text
    assert not any(line.startswith(("COPY", "ADD", "VOLUME")) for line in lines)
    for directory in ("/home/amoeba", CONFIG_TARGET, STATE_TARGET, "/backups"):
        assert directory in text
    assert "USER 1000:1000" in lines
    assert "chmod" not in text
    assert "ENV PYTHONUNBUFFERED=1" in lines


def test_neither_generated_file_sets_amoeba_home() -> None:
    assert "AMOEBA_HOME" not in dockerfile_text() + _rendered()


def test_the_dockerignore_holds_one_pattern_under_the_header() -> None:
    assert dockerignore_text() == f"{GENERATED_HEADER}*\n"
