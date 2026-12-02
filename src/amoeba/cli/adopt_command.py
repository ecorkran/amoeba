"""``amoeba adopt``: a CLI-only command (slice 264, D1, API Contracts).

It is no ``OperationName`` and has no MCP tool, and does not go through
``wiring.invoke``: the machine has no client file yet. Exit 0 when the store is handed
to the hub, 1 when the laptop or the hub says it cannot be adopted, 3 for every
operational error through the process boundary.
"""

from __future__ import annotations

import argparse
from typing import Any, Final

from amoeba.cli.exit_codes import EXIT_OK, EXIT_REJECTED
from amoeba.cli.help_format import add_command
from amoeba.cli.join_input import add_join_arguments, machine_id, read_code
from amoeba.cli.output import print_text_or_json
from amoeba.operations.adopt_local import AdoptRejected
from amoeba.wiring_adopt import AdoptReport, adopt

ADOPT_COMMAND: Final = "adopt"
#: The last line of a result: what an agent session must do (264 API Contracts).
SESSIONS_LINE: Final = (
    "An agent session opened before this release must be restarted; one opened "
    "since uses the hub from its next call."
)


def register_adopt(commands: Any, json_parent: argparse.ArgumentParser) -> None:
    parser = add_command(
        commands,
        ADOPT_COMMAND,
        "hand this machine's store to an empty hub and join it",
        parents=[json_parent],
    )
    parser.set_defaults(cli_only=ADOPT_COMMAND)
    parser.add_argument(
        "hub_address",
        metavar="ADDRESS",
        help="the hub's host or host:port (the port defaults to 8443)",
    )
    add_join_arguments(parser)


def _adopted_text(report: AdoptReport) -> str:
    counts = [f"  {table}: {count}" for table, count in report.counts.items()]
    return "\n".join(
        [
            f"adopted: the hub at {report.hub} now holds this machine's records, "
            f"and this machine is joined to it as {report.machine}",
            "records handed over:",
            *counts,
            f"the hub's config.yaml: {report.config.value}",
            f"the local store at {report.store} was handed over and is closed; "
            "`amoeba leave` puts the machine back on it",
            SESSIONS_LINE,
        ]
    )


def run_adopt(parser: argparse.ArgumentParser, arguments: argparse.Namespace) -> int:
    """Run `adopt`; a rejection is printed on stdout and is exit 1. A usage error
    exits 2 through ``parser``, before the wiring is called."""
    machine = machine_id(parser, arguments.id)
    result = adopt(arguments.hub_address, machine, read_code(parser, arguments.code))
    if isinstance(result, AdoptRejected):
        print_text_or_json(
            f"rejected: {result.message}",
            {
                "outcome": "rejected",
                "code": result.code.value,
                "message": result.message,
            },
            arguments.json,
        )
        return EXIT_REJECTED
    print_text_or_json(
        _adopted_text(result),
        {
            "outcome": "adopted",
            "hub": result.hub,
            "machine": result.machine,
            "counts": result.counts,
            "config": result.config.value,
            "store": str(result.store),
        },
        arguments.json,
    )
    return EXIT_OK
