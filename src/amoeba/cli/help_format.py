"""Help in ``cf --help``'s layout (slice 269, D8).

Every parser the command shows is made here: :func:`top_parser` for ``amoeba``,
:func:`add_command` for each command, and :func:`add_commands` for a parser that has
commands of its own. Their help reads, in order: the ``Usage:`` line, the description,
``Arguments:``, ``Options:`` with ``-h, --help`` last, and ``Commands:`` with one row
per command. Only the layout is changed here: parsing, error messages and exit codes
are argparse's.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterable, Sequence
from typing import Any, Final

from amoeba.operations.names import PROGRAM_NAME

USAGE_PREFIX: Final = "Usage: "
OPTIONS_TERM: Final = "[options]"
COMMAND_TERM: Final = "[command]"
COMMANDS_TITLE: Final = "Commands"
HELP_FLAG: Final = "--help"
#: argparse's own section titles, and what ``cf`` calls them.
SECTION_TITLES: Final = {"positional arguments": "Arguments", "options": "Options"}
#: How the usage line shows a positional, by its ``nargs``.
ARGUMENT_TERMS: Final[dict[int | str | None, str]] = {
    None: "<{}>",
    argparse.OPTIONAL: "[{}]",
    argparse.ZERO_OR_MORE: "[{}...]",
}


def _commands_of(action: argparse.Action) -> Sequence[argparse.Action] | None:
    """The listed commands of a subparsers action; ``None`` for any other action.
    argparse offers no public way to ask either."""
    if not isinstance(action, argparse._SubParsersAction):  # pyright: ignore[reportPrivateUsage]
        return None
    return action._get_subactions()  # pyright: ignore[reportPrivateUsage, reportUnknownMemberType]


def _command_row(command: argparse.Action) -> argparse.Action:
    """The command's row: its name, without its aliases, and its help line."""
    return argparse.Action([], command.dest, metavar=command.dest, help=command.help)


def _argument_term(action: argparse.Action) -> str:
    if _commands_of(action) is not None:
        return COMMAND_TERM
    return ARGUMENT_TERMS[action.nargs].format(action.metavar or action.dest)


def _usage(actions: Iterable[argparse.Action]) -> str:
    positionals = [action for action in actions if not action.option_strings]
    return " ".join(["%(prog)s", OPTIONS_TERM, *map(_argument_term, positionals)])


def _is_help(action: argparse.Action) -> bool:
    return HELP_FLAG in action.option_strings


class CommandHelp(argparse.HelpFormatter):
    """argparse's formatter, printing ``cf``'s usage line and sections."""

    def add_usage(
        self,
        usage: str | None,
        actions: Iterable[argparse.Action],
        groups: Iterable[Any],
        prefix: str | None = None,
    ) -> None:
        super().add_usage(
            _usage(actions) if usage is None else usage,
            actions,
            groups,
            USAGE_PREFIX if prefix is None else prefix,
        )

    def start_section(self, heading: str | None) -> None:
        if heading is not None:
            heading = SECTION_TITLES.get(heading, heading)
        super().start_section(heading)

    def add_arguments(self, actions: Iterable[argparse.Action]) -> None:
        # argparse adds -h first, as it makes the parser; the sort moves it last.
        for action in sorted(actions, key=_is_help):
            commands = _commands_of(action)
            if commands is None:
                self.add_argument(action)
                continue
            for command in commands:
                self.add_argument(_command_row(command))


def top_parser(description: str) -> argparse.ArgumentParser:
    """The ``amoeba`` parser itself."""
    return argparse.ArgumentParser(
        prog=PROGRAM_NAME, description=description, formatter_class=CommandHelp
    )


def add_commands(
    parser: argparse.ArgumentParser, *, dest: str, metavar: str | None = None
) -> Any:
    """``parser``'s required commands, listed under ``Commands:``. ``prog`` is passed
    so that a command's name follows its parser's name, not its usage line."""
    return parser.add_subparsers(
        title=COMMANDS_TITLE,
        dest=dest,
        required=True,
        metavar=metavar,
        prog=parser.prog,
    )


def add_command(
    commands: Any,
    name: str,
    summary: str,
    *,
    parents: Sequence[argparse.ArgumentParser] = (),
    aliases: Sequence[str] = (),
    listed: bool = True,
) -> argparse.ArgumentParser:
    """One command's parser. ``summary`` is its description and, when ``listed``, its
    row under ``Commands:``; an unlisted command still runs and answers ``--help``."""
    row = {"help": summary} if listed else {}
    return commands.add_parser(
        name,
        description=summary,
        parents=list(parents),
        aliases=list(aliases),
        formatter_class=CommandHelp,
        **row,
    )
