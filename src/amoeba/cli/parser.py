"""The ``amoeba`` argument parser (slices 222 to 229): one subcommand per operation.

Each command is registered under its ``OperationName.cli_name`` (``handle-pause``,
``mark-read``); an old underscore name is no alias, so it gets argparse's
invalid-choice error and exit 2. Every command takes ``-j``/``--json`` after its name,
through one parent parser. A subparser records its operation as ``operation``.
"""

from __future__ import annotations

import argparse
from importlib.metadata import version
from typing import Any

from amoeba.cli.adopt_command import register_adopt
from amoeba.cli.help_format import add_command, add_commands, top_parser
from amoeba.cli.hub_commands import register_hub
from amoeba.cli.init_command import register_init
from amoeba.cli.join_command import register_join, register_leave
from amoeba.cli.record_said_command import register_record_said
from amoeba.cli.registration_activity import register_activity
from amoeba.cli.registration_arguments import (
    register_add,
    register_list,
    register_rm,
)
from amoeba.cli.registration_messages import register_messages
from amoeba.cli.render.commands import CASES_THROUGH_FLAG, THROUGH_FLAG
from amoeba.cli.report_machine_command import register_report_machine
from amoeba.cli.report_turn_command import register_report_turn
from amoeba.cli.resume_command import register_resume_run
from amoeba.cli.stand_in_command import register_stand_in
from amoeba.cli.version_command import VERSION_FLAGS
from amoeba.cli.view_command import register_view
from amoeba.cli.wake_command import register_wake_run
from amoeba.config.home import PACKAGE_NAME
from amoeba.operations.names import OperationName
from amoeba.operations.session_models import SHORT_SESSION_ID_CHARS


def _json_parent() -> argparse.ArgumentParser:
    """The parent parser that gives every command ``-j``/``--json``."""
    parent = argparse.ArgumentParser(add_help=False)
    parent.add_argument(
        "-j",
        "--json",
        action="store_true",
        help="print the result as JSON instead of text",
    )
    return parent


def _command(
    commands: Any, json_parent: argparse.ArgumentParser, name: OperationName, help: str
) -> argparse.ArgumentParser:
    parser = add_command(commands, name.cli_name, help, parents=[json_parent])
    parser.set_defaults(operation=name)
    return parser


def _add_paused_at(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--paused-at",
        metavar="TIMESTAMP",
        help="the pause, as `sq runs wait --json` prints it (default: the latest)",
    )


def build_parser() -> argparse.ArgumentParser:
    """The command's parser; one subcommand per ``OperationName``."""
    parser = top_parser("Amoeba: the program tool.")
    # ``cli.main`` prints it before parsing; the entry here is the help line.
    parser.add_argument(
        *VERSION_FLAGS,
        action="version",
        version=version(PACKAGE_NAME),
        help="print the installed version and exit",
    )
    commands = add_commands(parser, dest="command")
    parent = _json_parent()
    register_add(commands, parent)
    register_rm(commands, parent)
    register_list(commands, parent)
    pause_parser = _command(
        commands,
        parent,
        OperationName.HANDLE_PAUSE,
        "answer a paused run's question and resume it, or record it as waiting",
    )
    pause_parser.add_argument("run_id", help="the paused run (run in its checkout)")
    answer_parser = _command(
        commands,
        parent,
        OperationName.ANSWER,
        "record the PM's answer to a question, then resume the run",
    )
    answer_parser.add_argument("run_id", help="the run the question was asked in")
    _add_paused_at(answer_parser)
    answer_parser.add_argument("--text", required=True, help="the answer")
    status_parser = _command(
        commands,
        parent,
        OperationName.STATUS,
        "runs, pauses and questions waiting on the PM, per program and member",
    )
    status_parser.add_argument(
        "--program", metavar="ID", help="only this program (default: see the contract)"
    )
    status_parser.add_argument(
        "--all",
        action="store_true",
        help="also show the runs that do not need you",
    )
    decisions_parser = _command(
        commands,
        parent,
        OperationName.DECISIONS,
        "answers recorded and cases decided since the PM's markers, or since a time",
    )
    decisions_parser.add_argument(
        "--since",
        metavar="ISO-8601",
        help="start at this time, with a UTC offset (default: after the markers)",
    )
    decisions_parser.add_argument("--program", metavar="ID", help="only this program")
    mark_read_parser = _command(
        commands,
        parent,
        OperationName.MARK_READ,
        "move the PM's markers forward to the last answer and the last case seen",
    )
    mark_read_parser.add_argument(
        THROUGH_FLAG,
        type=int,
        metavar="SEQ",
        help="answers: the read_through of a decisions call",
    )
    mark_read_parser.add_argument(
        CASES_THROUGH_FLAG,
        type=int,
        metavar="NUMBER",
        help="decided cases: the cases_read_through of a decisions call",
    )
    dismiss_parser = _command(
        commands,
        parent,
        OperationName.DISMISS,
        "close a question that has no answer to deliver; the run stays paused",
    )
    dismiss_parser.add_argument("run_id", help="the run the question was asked in")
    _add_paused_at(dismiss_parser)
    dismiss_parser.add_argument("--reason", required=True, help="why it is closed")
    retract_parser = _command(
        commands,
        parent,
        OperationName.RETRACT,
        "stop a PM answer being precedent; it stays delivered and listed",
    )
    retract_parser.add_argument(
        "answer_seq", type=int, help="the answer's seq, from `amoeba decisions`"
    )
    retract_parser.add_argument("--reason", required=True, help="why it is retracted")
    _register_release_commands(commands, parent)
    register_messages(commands, parent)
    _register_standing_commands(commands, parent)
    _register_said_command(commands, parent)
    _register_session_command(commands, parent)
    _register_needs_you_command(commands, parent)
    register_activity(commands, parent)
    register_wake_run(commands)
    register_resume_run(commands)
    register_report_machine(commands)
    register_join(commands, parent)
    register_leave(commands, parent)
    register_adopt(commands, parent)
    register_hub(commands, parent)
    register_view(commands)
    register_stand_in(commands)
    register_record_said(commands)
    register_report_turn(commands)
    register_init(commands)
    return parser


def _register_release_commands(commands: Any, parent: argparse.ArgumentParser) -> None:
    """``report-release`` and ``changes`` (slice 227). No flag is ``required=True``:
    an absent flag is left out of the document, so the operation rejects it with the
    same detail on both doors."""
    report_parser = _command(
        commands,
        parent,
        OperationName.REPORT_RELEASE,
        "report what a merge or release changed for the repos that depend on this one",
    )
    report_parser.add_argument("--commit", help="the full hash of the reported commit")
    report_parser.add_argument(
        "--version", help="the release tag, when the commit is a release"
    )
    report_parser.add_argument(
        "--changed", help="what changed, for a user of this repo"
    )
    report_parser.add_argument(
        "--touched",
        action="append",
        help="one thing that changed; repeat for each",
    )
    mode = report_parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--correct",
        action="store_true",
        help="replace the text of a report already made",
    )
    mode.add_argument(
        "--withdraw", action="store_true", help="take a report back entirely"
    )
    changes_parser = _command(
        commands,
        parent,
        OperationName.CHANGES,
        "what this repo's providers reported since a time",
    )
    changes_parser.add_argument(
        "--since",
        metavar="ISO-8601",
        help="start at this time, with a UTC offset",
    )


def _register_standing_commands(commands: Any, parent: argparse.ArgumentParser) -> None:
    """``standing`` and ``withdraw`` (slice 230). Neither takes a working directory."""
    standing_parser = _command(
        commands,
        parent,
        OperationName.STANDING,
        "record a ruling the PM gave for every later case it covers",
    )
    standing_parser.add_argument(
        "--text", required=True, help="the PM's ruling, in the PM's own words"
    )
    reach = standing_parser.add_mutually_exclusive_group()
    reach.add_argument("--program", metavar="ID", help="only this program's members")
    reach.add_argument(
        "--member", metavar="NAME", help="only this member (Context Forge name or id)"
    )
    withdraw_parser = _command(
        commands,
        parent,
        OperationName.WITHDRAW,
        "take back a standing answer; later questions are no longer sent it",
    )
    withdraw_parser.add_argument(
        "standing_id", type=int, help="the standing answer's id, from `list standing`"
    )
    withdraw_parser.add_argument("--reason", required=True, help="why it is withdrawn")


def _register_said_command(commands: Any, parent: argparse.ArgumentParser) -> None:
    """``said`` (slice 271). The operation refuses a number with ``--session``."""
    said_parser = _command(
        commands,
        parent,
        OperationName.SAID,
        "what the user typed or chose in a session or on Amoeba's page",
    )
    said_parser.add_argument(
        "number", nargs="?", type=int, help="the record with this number"
    )
    said_parser.add_argument(
        "--session",
        metavar="ID",
        help="that session's records (default: this repo's, on this machine)",
    )


def _register_needs_you_command(commands: Any, parent: argparse.ArgumentParser) -> None:
    """``needs-you`` (slice 383)."""
    _command(
        commands,
        parent,
        OperationName.NEEDS_YOU,
        "everything that waits on you, on every machine",
    )


def _register_session_command(commands: Any, parent: argparse.ArgumentParser) -> None:
    """``session`` (slice 382)."""
    session_parser = _command(
        commands,
        parent,
        OperationName.SESSION,
        "one session: its reports, your words in it, and its checkout's work",
    )
    session_parser.add_argument(
        "session",
        metavar="ID",
        help=(
            f"the session's id, or its first {SHORT_SESSION_ID_CHARS} or more "
            "characters while it runs, from `list sessions`"
        ),
    )
