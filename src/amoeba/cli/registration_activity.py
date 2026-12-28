"""The arguments of ``activity`` and the request they build (slice 384).

No value is checked here: the operation refuses a bad one, so both doors give the same
result.
"""

from __future__ import annotations

import argparse
from typing import Any

from amoeba.cli.help_format import add_command
from amoeba.operations.names import OperationName
from amoeba.store.vocabulary import ActivityKind


def register_activity(commands: Any, json_parent: argparse.ArgumentParser) -> None:
    name = OperationName.ACTIVITY
    parser = add_command(
        commands,
        name.cli_name,
        "what happened across every repo and machine, newest first",
        parents=[json_parent],
    )
    parser.set_defaults(operation=name)
    parser.add_argument(
        "record",
        nargs="?",
        help="show this record in full: a line's <kind>:<id>, with no other argument",
    )
    parser.add_argument("--program", metavar="ID", help="only this program")
    parser.add_argument(
        "--member",
        metavar="MEMBER",
        help="only this member (name or id; a removed one's id)",
    )
    parser.add_argument("--machine", metavar="NAME", help="only this machine")
    parser.add_argument(
        "--kind", metavar="KIND", help=f"only this kind: {', '.join(ActivityKind)}"
    )
    parser.add_argument(
        "--unread",
        action="store_true",
        help="only the answers and the decided cases not marked read",
    )
    parser.add_argument(
        "--before",
        metavar="POSITION",
        help="go on from here: the position the last list ended with",
    )


def activity_document(arguments: argparse.Namespace) -> dict[str, object]:
    """The ``activity`` document: the arguments given."""
    given = {
        "record": arguments.record,
        "program": arguments.program,
        "member": arguments.member,
        "machine": arguments.machine,
        "kind": arguments.kind,
        "unread": True if arguments.unread else None,
        "before": arguments.before,
    }
    return {name: value for name, value in given.items() if value is not None}
