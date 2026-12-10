"""``amoeba --version`` prints the installed package's version (issue #39)."""

from __future__ import annotations

import sys
from collections.abc import Iterator
from importlib.metadata import version
from pathlib import Path

import pytest
from hub.in_process_hub import InProcessHub
from hub_version_support import FAILURES, answer_without_a_version, join_this_home

from amoeba.cli.main import main
from amoeba.cli.parser import PACKAGE_NAME
from amoeba.config.home import HOME_VARIABLE, HUB_FILE_NAME
from amoeba.program_version import program_version


@pytest.mark.parametrize("flag", ["--version", "-v"])
def test_version_flag_prints_the_installed_version_and_exits_zero(
    flag: str, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main([flag])

    assert exit_info.value.code == 0
    assert capsys.readouterr().out == f"{version(PACKAGE_NAME)}\n"


def test_help_lists_the_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        main(["--help"])

    assert "--version" in capsys.readouterr().out


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path / "hub") as running:
        yield running


def _printed(capsys: pytest.CaptureFixture[str], flag: str = "--version") -> list[str]:
    capsys.readouterr()
    with pytest.raises(SystemExit) as exit_info:
        main([flag])
    assert exit_info.value.code == 0
    return capsys.readouterr().out.splitlines()


def test_the_console_scripts_path_reads_sys_argv(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "argv", ["amoeba", "--version"])

    with pytest.raises(SystemExit) as exit_info:
        main()

    assert exit_info.value.code == 0
    assert capsys.readouterr().out == f"{version(PACKAGE_NAME)}\n"


@pytest.mark.parametrize("flag", ["--version", "-v"])
def test_a_joined_machine_also_names_the_hubs_version(
    flag: str, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    join_this_home(hub)

    assert _printed(capsys, flag) == [
        program_version(),
        f"hub {hub.address}: {program_version()}",
    ]


def test_a_hub_that_names_no_version_is_older_than_this_build(
    hub: InProcessHub,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    join_this_home(hub)
    answer_without_a_version(monkeypatch)

    assert _printed(capsys) == [
        program_version(),
        f"hub {hub.address}: version unknown (older than {program_version()})",
    ]


@pytest.mark.parametrize("failure", FAILURES)
def test_a_failure_prints_the_errors_message_and_exits_zero(
    failure: str, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    cause, words, _code = FAILURES[failure]
    join_this_home(hub)
    cause(hub)

    first, *rest = _printed(capsys)
    # The error's own message follows, over more than one line for a YAML error.
    second = "\n".join(rest)

    assert first == program_version()
    assert second.startswith("hub: ")
    assert words in second


def test_a_hub_home_prints_one_line(
    amoeba_home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (amoeba_home / HUB_FILE_NAME).write_text("port: 1\n", encoding="utf-8")

    assert _printed(capsys) == [program_version()]


def test_a_home_that_cannot_be_used_is_reported_on_the_second_line(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(HOME_VARIABLE, "relative/home")

    first, second = _printed(capsys)

    assert first == program_version()
    assert second.startswith("hub: ")
