"""On the host ``amoeba hub init`` set up, an admin command runs in the container."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from amoeba.cli import hub_container
from amoeba.cli.main import EXIT_ERROR, main
from amoeba.config.home import HUB_DIRECTORY_NAME, state_layout
from amoeba.hub.init_files import COMPOSE_NAME


@pytest.fixture
def hub_host(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A ``HOME`` holding the hub directory and its compose file."""
    monkeypatch.setenv("HOME", str(tmp_path))
    hub_dir = tmp_path / HUB_DIRECTORY_NAME
    hub_dir.mkdir()
    (hub_dir / COMPOSE_NAME).write_text("services: {}\n", encoding="utf-8")
    return hub_dir


def test_a_hub_command_on_the_hub_host_runs_in_the_container(
    hub_host: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    ran: list[list[str]] = []

    def fake_run(command: list[str], check: bool) -> subprocess.CompletedProcess[str]:
        ran.append(command)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(hub_container.subprocess, "run", fake_run)

    assert main(["hub", "rm", "alpha"]) == 0

    expected = ["docker", "exec", "amoeba-hub-1", "amoeba", "hub", "rm", "alpha"]
    assert ran == [expected]
    assert "docker exec amoeba-hub-1 amoeba hub rm alpha" in capsys.readouterr().err


def test_no_docker_on_the_hub_host_says_so(
    hub_host: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv("PATH", "")

    assert main(["hub", "list"]) == EXIT_ERROR
    assert "`docker` was not found" in capsys.readouterr().err


def test_a_home_with_a_hub_config_is_not_forwarded(hub_host: Path) -> None:
    layout = state_layout()
    layout.hub_file.parent.mkdir(parents=True, exist_ok=True)
    layout.hub_file.write_text("", encoding="utf-8")

    assert hub_container.hub_container_command(layout, ["hub", "list"]) is None


def test_a_machine_with_no_hub_directory_is_not_forwarded(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))

    assert hub_container.hub_container_command(state_layout(), ["hub", "list"]) is None
