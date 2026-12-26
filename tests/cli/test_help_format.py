"""Every command's help is in ``cf --help``'s layout (slice 269, D8)."""

from __future__ import annotations

import argparse
import re
from collections.abc import Iterator
from typing import Final, cast

import pytest

from amoeba.cli.exit_codes import EXIT_OK, EXIT_USAGE
from amoeba.cli.help_format import CommandHelp
from amoeba.cli.main import main
from amoeba.cli.parser import build_parser
from amoeba.cli.record_said_command import RECORD_SAID_COMMAND
from amoeba.cli.report_turn_command import REPORT_TURN_COMMAND
from amoeba.cli.stand_in_command import STAND_IN_COMMAND
from amoeba.operations.resume_run import RESUME_RUN_COMMAND
from amoeba.operations.wake_run import WAKE_RUN_COMMAND
from amoeba.operations.work_start import REPORT_MACHINE_COMMAND

#: The terminal width the design's mock is drawn at.
COLUMNS: Final = "80"
INTERNAL: Final = (
    WAKE_RUN_COMMAND,
    RESUME_RUN_COMMAND,
    REPORT_MACHINE_COMMAND,
    STAND_IN_COMMAND,
    RECORD_SAID_COMMAND,
    REPORT_TURN_COMMAND,
)
#: ``amoeba``, a command, or a command's command.
PROG: Final = re.compile(r"amoeba( [a-z-]+){0,2}")
#: The first lines of ``amoeba --help``, as the design draws them.
TOP_HELP: Final = """\
Usage: amoeba [options] [command]

Amoeba: the program tool.

Options:
  -v, --version   print the installed version and exit
  -h, --help      show this help message and exit

Commands:
  add             register this repo (or --project) as a member of a program
  rm              remove members, dependency pairs or the concept (default:
                  this repo)
"""


@pytest.fixture(autouse=True)
def _terminal_width(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COLUMNS", COLUMNS)


def _commands(parser: argparse.ArgumentParser) -> dict[str, argparse.ArgumentParser]:
    """Each command's parser by its own name; an alias is no second command."""
    found: dict[str, argparse.ArgumentParser] = {}
    for action in parser._actions:  # pyright: ignore[reportPrivateUsage]
        choices = getattr(action, "choices", None)
        if isinstance(choices, dict):
            for child in cast("dict[str, argparse.ArgumentParser]", choices).values():
                found[child.prog.split()[-1]] = child
    return found


def _tree(parser: argparse.ArgumentParser) -> Iterator[argparse.ArgumentParser]:
    yield parser
    for child in _commands(parser).values():
        yield from _tree(child)


def _section(shown: str, title: str) -> list[str]:
    """The lines under ``title:``, up to the next blank line."""
    return shown.split(f"\n{title}:\n", 1)[1].split("\n\n", 1)[0].splitlines()


def _help(capsys: pytest.CaptureFixture[str], *command: str) -> str:
    with pytest.raises(SystemExit) as exited:
        main([*command, "--help"])
    assert exited.value.code == EXIT_OK
    return capsys.readouterr().out


def test_the_walk_reaches_the_hubs_commands() -> None:
    progs = {parser.prog for parser in _tree(build_parser())}

    assert {"amoeba", "amoeba list", "amoeba wake-run", "amoeba hub serve"} <= progs


@pytest.mark.parametrize(
    "parser", list(_tree(build_parser())), ids=lambda parser: parser.prog
)
def test_every_parser_prints_the_layout(parser: argparse.ArgumentParser) -> None:
    shown = parser.format_help()

    assert parser.formatter_class is CommandHelp
    assert PROG.fullmatch(parser.prog)
    assert shown.startswith(f"Usage: {parser.prog} [options]")
    assert parser.description
    assert " ".join(parser.description.split()) in " ".join(shown.split())
    assert _section(shown, "Options")[-1].strip().startswith("-h, --help")
    assert "{" not in shown
    assert "positional arguments" not in shown


def test_amoeba_help_reads_as_cf_help_does(
    capsys: pytest.CaptureFixture[str],
) -> None:
    shown = _help(capsys)

    assert shown.startswith(TOP_HELP)
    assert "(remove)" not in shown


def test_amoeba_help_lists_every_command_but_the_internal_ones(
    capsys: pytest.CaptureFixture[str],
) -> None:
    lines = _section(_help(capsys), "Commands")
    listed = [line.split()[0] for line in lines if not line.startswith("   ")]

    registered = [name for name in _commands(build_parser()) if name not in INTERNAL]
    assert listed == registered
    column = lines[0].index("register")
    assert all(line[column - 1] == " " and line[column] != " " for line in lines)


@pytest.mark.parametrize(
    ("command", "usage"),
    [
        (("list",), "Usage: amoeba list [options] [SUBJECT]"),
        (("rm",), "Usage: amoeba rm [options] [MEMBER...]"),
        (("answer",), "Usage: amoeba answer [options] <run_id>"),
        (("join",), "Usage: amoeba join [options] [ADDRESS]"),
        (("adopt",), "Usage: amoeba adopt [options] <ADDRESS>"),
        (("status",), "Usage: amoeba status [options]"),
        (("hub",), "Usage: amoeba hub [options] [command]"),
        (("hub", "invite"), "Usage: amoeba hub invite [options] <machine>"),
    ],
)
def test_a_commands_usage_line_names_its_arguments(
    capsys: pytest.CaptureFixture[str], command: tuple[str, ...], usage: str
) -> None:
    assert _help(capsys, *command).splitlines()[0] == usage


def test_list_help_has_its_arguments_and_options(
    capsys: pytest.CaptureFixture[str],
) -> None:
    shown = _help(capsys, "list")

    assert (
        "\n\nlist the members in scope (default), or what is registered\n\n"
        "Arguments:\n  SUBJECT" in shown
    )
    assert "\n\nOptions:\n  -j, --json" in shown
    assert "Commands:" not in shown


def test_hub_help_lists_the_hubs_commands(
    capsys: pytest.CaptureFixture[str],
) -> None:
    shown = _help(capsys, "hub")

    assert "\n\nrun the hub, and manage its machines\n\nOptions:\n" in shown
    names = [line.split()[0] for line in _section(shown, "Commands")]
    assert names == [
        "init",
        "serve",
        "invite",
        "list",
        "rm",
        "backup",
        "empty",
    ]
    assert "Arguments:" not in shown


@pytest.mark.parametrize("command", INTERNAL)
def test_an_unlisted_command_still_answers_help(
    capsys: pytest.CaptureFixture[str], command: str
) -> None:
    shown = _help(capsys, command)

    assert shown.startswith(f"Usage: amoeba {command} [options]")
    assert "\n\ninternal: " in shown
    assert command not in _help(capsys)


@pytest.mark.parametrize(
    ("command", "usage"),
    [
        ((), "Usage: amoeba [options] [command]\n"),
        (("hub",), "Usage: amoeba hub [options] [command]\n"),
    ],
)
def test_no_command_is_still_a_usage_error(
    capsys: pytest.CaptureFixture[str], command: tuple[str, ...], usage: str
) -> None:
    with pytest.raises(SystemExit) as exited:
        main([*command])

    assert exited.value.code == EXIT_USAGE
    assert capsys.readouterr().err.startswith(usage)
