"""The flags of ``add``, ``rm`` and ``list`` and the requests they build (slice 229).

``add`` and ``rm`` flags map to request fields once, here: ``--rules P`` (repeatable)
is ``rules_paths: [P...]``; ``--default-rules`` is ``rules_default: true``;
``--no-rules`` is ``rules_paths: []``; ``--allow K`` is ``authorize_allow: [K...]``;
``--no-allow`` is ``authorize_allow: []``; ``--deny`` and ``--no-deny`` likewise. A
flag not given leaves its field omitted, which leaves the stored value alone.
``--wake-command C`` is ``wake_command: C`` and ``--no-wake-command`` is
``wake_command: null`` (244).
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from typing import Any, Final

from amoeba.cli.help_format import add_command
from amoeba.cli.registration_questions import check_question_usage
from amoeba.cli.render.commands import CASES_THROUGH_FLAG, THROUGH_FLAG
from amoeba.operations.list_view import ALL_NOT_ACCEPTED, SUBJECT_ALIASES, ListSubject
from amoeba.operations.names import OperationName
from amoeba.store.vocabulary import ConsumedMode

#: Splits ``MEMBER:PATH``, ``PROVIDER:CONSUMER`` and ``PROVIDER:MODE``.
SEPARATOR: Final = ":"

#: Every ``add`` flag and the value it has when it was not given.
_ADD_DEFAULTS: Final = {
    "program": None,
    "project": None,
    "name": None,
    "attach_to": None,
    "new_member": False,
    "rules": None,
    "default_rules": False,
    "no_rules": False,
    "allow": None,
    "no_allow": False,
    "deny": None,
    "no_deny": False,
    "depends_on": None,
    "concept": None,
    "wake_command": None,
    "no_wake_command": False,
}

#: What ``add --help`` says about a wake command (244 D1, D12): it is unattended.
WAKE_COMMAND_HELP: Final = (
    "the command Amoeba starts, unattended and with your privileges, in this repo's "
    "checkout when a request arrives for it and no agent is live there. It runs "
    "without a shell and sees only a fixed set of environment variables. It is "
    "shown in plain text by status and list members -j, so it must carry no secret "
    "(put the secret in a script that loads it), and it must carry its own cost or "
    "time cap, which Amoeba cannot check"
)


def _split_once(text: str, flag: str, what: str) -> tuple[str, str]:
    """``LEFT:RIGHT`` split at the first ``:``; an empty side is a usage error."""
    left, separator, right = text.partition(SEPARATOR)
    if not (separator and left.strip() and right.strip()):
        raise argparse.ArgumentTypeError(f"{flag} takes {what}, got {text!r}")
    return left.strip(), right.strip()


def concept_argument(text: str) -> tuple[str, str]:
    return _split_once(text, "--concept", "MEMBER:PATH")


def depends_on_argument(text: str) -> tuple[str, str | None]:
    """``PROVIDER`` or ``PROVIDER:MODE`` with MODE one of the consumed modes."""
    provider, separator, mode = text.rpartition(SEPARATOR)
    if not separator:
        return text.strip(), None
    modes = [member.value for member in ConsumedMode]
    if not provider.strip() or mode not in modes:
        raise argparse.ArgumentTypeError(
            f"--depends-on takes PROVIDER or PROVIDER:MODE, MODE one of "
            f"{', '.join(modes)}; got {text!r}"
        )
    return provider.strip(), mode


def pair_argument(text: str) -> str:
    _split_once(text, "--pair", "PROVIDER:CONSUMER")
    return text


def register_add(
    commands: Any, json_parent: argparse.ArgumentParser
) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        OperationName.ADD.cli_name,
        "register this repo (or --project) as a member of a program",
        parents=[json_parent],
    )
    parser.set_defaults(operation=OperationName.ADD)
    parser.add_argument(
        "--program",
        metavar="ID",
        help="the program; a registered member joins it (default: the member's one "
        "program, else a new one named for its Context Forge project)",
    )
    choose = parser.add_mutually_exclusive_group()
    choose.add_argument(
        "--project",
        metavar="NAME",
        help="an existing member's name or id (default: this directory's checkout)",
    )
    choose.add_argument(
        "--attach-to",
        metavar="NAME",
        help="attach this checkout to that member, which has no checkout yet",
    )
    choose.add_argument(
        "--new-member",
        action="store_true",
        help="make a new member of this checkout, whatever its origin remote says",
    )
    parser.add_argument(
        "--name",
        metavar="NAME",
        help="set or change the member's name (default: the Context Forge name)",
    )
    rules = parser.add_mutually_exclusive_group()
    rules.add_argument(
        "--rules",
        action="append",
        metavar="PATH",
        help="rules file (repeatable); replaces the member's rules",
    )
    rules.add_argument(
        "--default-rules", action="store_true", help="read the config's default rules"
    )
    rules.add_argument("--no-rules", action="store_true", help="read no rules")
    for name in ("allow", "deny"):
        group = parser.add_mutually_exclusive_group()
        group.add_argument(
            f"--{name}",
            action="append",
            metavar="KEY",
            help=f"authorize item to {name} (repeatable); replaces "
            f"the member's {name} list",
        )
        group.add_argument(
            f"--no-{name}", action="store_true", help=f"store an empty {name} list"
        )
    parser.add_argument(
        "--depends-on",
        action="append",
        type=depends_on_argument,
        metavar="PROVIDER[:MODE]",
        help="consume a provider (repeatable); MODE is from_source or from_release",
    )
    parser.add_argument(
        "--concept",
        type=concept_argument,
        metavar="MEMBER:PATH",
        help="set the program's concept",
    )
    waking = parser.add_mutually_exclusive_group()
    waking.add_argument("--wake-command", metavar="COMMAND", help=WAKE_COMMAND_HELP)
    waking.add_argument(
        "--no-wake-command",
        action="store_true",
        help="clear the member's wake command, so nothing wakes it",
    )
    parser.add_argument(
        "--file",
        metavar="PATH",
        help="register from a request "
        "document (YAML); - reads standard input; no other flag "
        "may be given",
    )
    return parser


def register_rm(
    commands: Any, json_parent: argparse.ArgumentParser
) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        OperationName.RM.cli_name,
        "remove members, dependency pairs or the concept (default: this repo)",
        aliases=["remove"],
        parents=[json_parent],
    )
    parser.set_defaults(operation=OperationName.RM)
    parser.add_argument(
        "members",
        nargs="*",
        metavar="MEMBER",
        help="members' names or ids",
    )
    parser.add_argument(
        "--pair",
        action="append",
        type=pair_argument,
        metavar="PROVIDER:CONSUMER",
        help="remove a dependency pair (repeatable)",
    )
    parser.add_argument(
        "--concept", action="store_true", help="clear the program's concept"
    )
    parser.add_argument(
        "--program",
        metavar="ID",
        help="the program: a member named leaves it and stays in its others (without "
        "this it is removed from every program)",
    )
    parser.add_argument(
        "--checkout",
        metavar="PATH",
        help="remove this machine's checkout stored at PATH (absolute, as list "
        "members -j shows it) and leave the member",
    )
    return parser


def register_list(
    commands: Any, json_parent: argparse.ArgumentParser
) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        OperationName.LIST.cli_name,
        "list every member (default), or what is registered",
        parents=[json_parent],
    )
    parser.set_defaults(operation=OperationName.LIST)
    subjects = [*(subject.value for subject in ListSubject), *SUBJECT_ALIASES]
    parser.add_argument(
        "subject",
        nargs="?",
        choices=subjects,
        metavar="SUBJECT",
        help=f"one of {', '.join(subjects)} (default: every member)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help=(
            "also show settled questions, programs with no members, "
            "withdrawn standing answers and mandates that have ended"
        ),
    )
    parser.add_argument("--program", metavar="ID", help="only this program")
    return parser


def check_usage(parser: argparse.ArgumentParser, arguments: argparse.Namespace) -> None:
    """The combinations argparse cannot refuse by itself; exits 2 through ``parser``."""
    operation = getattr(arguments, "operation", None)
    if operation in (OperationName.ANSWER, OperationName.DISMISS):
        check_question_usage(arguments)
    if operation is OperationName.ADD and arguments.file is not None:
        others = [
            name
            for name, unset in _ADD_DEFAULTS.items()
            if getattr(arguments, name) != unset
        ]
        if others:
            flags = ", ".join("--" + name.replace("_", "-") for name in others)
            parser.error(f"--file cannot be combined with {flags}")
    if operation is OperationName.LIST and arguments.all and arguments.subject:
        subject = SUBJECT_ALIASES.get(arguments.subject) or ListSubject(
            arguments.subject
        )
        if subject in ALL_NOT_ACCEPTED:
            parser.error(f"--all does not apply to {arguments.subject}")
    if operation is OperationName.MARK_READ and (
        arguments.through is None and arguments.cases_through is None
    ):
        parser.error(f"give {THROUGH_FLAG}, {CASES_THROUGH_FLAG} or both")


def add_document(
    arguments: argparse.Namespace, read_file: Callable[[str], object]
) -> dict[str, Any]:
    """The ``add`` request: the bulk document of ``--file``, or the given flags."""
    if arguments.file is not None:
        return {"bulk": read_file(arguments.file)}
    document: dict[str, Any] = {}
    for name in ("program", "project", "name", "attach_to"):
        if getattr(arguments, name) is not None:
            document[name] = getattr(arguments, name)
    if arguments.new_member:
        document["new_member"] = True
    if arguments.rules is not None:
        document["rules_paths"] = list(arguments.rules)
    if arguments.default_rules:
        document["rules_default"] = True
    if arguments.no_rules:
        document["rules_paths"] = []
    for name in ("allow", "deny"):
        given = getattr(arguments, name)
        if given is not None:
            document[f"authorize_{name}"] = list(given)
        if getattr(arguments, f"no_{name}"):
            document[f"authorize_{name}"] = []
    if arguments.depends_on is not None:
        document["depends_on"] = [
            {"provider": provider} | ({} if mode is None else {"consumed": mode})
            for provider, mode in arguments.depends_on
        ]
    if arguments.concept is not None:
        member, path = arguments.concept
        document["concept"] = {"member": member, "path": path}
    if arguments.wake_command is not None:
        document["wake_command"] = arguments.wake_command
    if arguments.no_wake_command:
        document["wake_command"] = None
    return document


def rm_document(arguments: argparse.Namespace) -> dict[str, Any]:
    document: dict[str, Any] = {}
    if arguments.members:
        document["members"] = list(arguments.members)
    if arguments.pair is not None:
        document["pairs"] = list(arguments.pair)
    if arguments.concept:
        document["concept"] = True
    if arguments.program is not None:
        document["program"] = arguments.program
    if arguments.checkout is not None:
        document["checkout"] = arguments.checkout
    return document


def list_document(arguments: argparse.Namespace) -> dict[str, Any]:
    document: dict[str, Any] = {}
    if arguments.subject is not None:
        document["subject"] = arguments.subject
    if arguments.all:
        document["all"] = True
    if arguments.program is not None:
        document["program"] = arguments.program
    return document
