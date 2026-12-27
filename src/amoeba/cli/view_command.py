"""``amoeba view``: a CLI-only command (slice 380, D1, D2, D10, API Contracts).

Joined, it makes a one-time code on the hub (the step ``view_code``) and prints the
link, when it ends and the pinned certificate's fingerprint, then opens the link and
exits. With no hub it serves the same page on loopback from the local store
(``cli/view_local.py``). ``--sign-out-all`` ends every sign-in on either kind of
machine. Exit 0 on success, 1 for ``--port`` on a joined machine, 3 for every
operational error through the process boundary.
"""

from __future__ import annotations

import argparse
import sys
import webbrowser
from collections.abc import Callable
from typing import Any, Final

from amoeba.cli.exit_codes import EXIT_OK, EXIT_REJECTED
from amoeba.cli.help_format import add_command
from amoeba.cli.view_local import CODE_FRAGMENT, serve_loopback
from amoeba.client.client_file import ClientFile
from amoeba.client.errors import HubRefusedError
from amoeba.config.home import pinned_cert_path, state_layout
from amoeba.operations.shown_commands import VIEW_COMMAND
from amoeba.operations.steps.models_view import (
    VIEW_CODE,
    VIEW_SIGN_OUT_ALL,
    ViewCodeReply,
    ViewCodeRequest,
    ViewSignOutAllRequest,
)
from amoeba.wire.fingerprint import fingerprint_pairs
from amoeba.wire.protocol import HUB_OLDER_MESSAGE, VIEW_PATH, RefusalCode
from amoeba.wiring import load_config
from amoeba.wiring_door import joined, steps_for
from amoeba.wiring_steps import LastReply

#: Opens a link; returns whether a browser took it. Tests pass their own.
type LinkOpener = Callable[[str], object]

PORT_ON_A_JOINED_MACHINE: Final = (
    "--port is for a machine with no hub: this machine is joined, and its page is "
    "the hub's"
)
SIGN_OUT_FLAG_ALONE: Final = "--sign-out-all takes no other option"
#: The three lines of a joined machine's output, left-aligned to one column.
LABEL_WIDTH: Final = 14


def register_view(commands: Any) -> argparse.ArgumentParser:
    parser = add_command(
        commands,
        VIEW_COMMAND,
        "open the page of your machines and sessions in a browser",
    )
    parser.set_defaults(cli_only=VIEW_COMMAND)
    parser.add_argument(
        "--no-open",
        action="store_true",
        help="print the link without opening it",
    )
    parser.add_argument(
        "--port",
        type=int,
        metavar="N",
        help="with no hub: the port to serve on (default: any free one)",
    )
    parser.add_argument(
        "--sign-out-all",
        action="store_true",
        help="end every browser's sign-in and every unused link",
    )
    return parser


def view_link(address: str, code: str) -> str:
    """The link a joined machine prints; the code is in the fragment, so a browser
    never sends it (D1)."""
    return f"https://{address}{VIEW_PATH}{CODE_FRAGMENT}{code}"


def _line(label: str, text: str) -> str:
    return f"{label + ':':<{LABEL_WIDTH}}{text}"


def _joined_lines(client: ClientFile, reply: ViewCodeReply) -> list[str]:
    ends = reply.expires_at.astimezone().strftime("%H:%M")
    pinned = fingerprint_pairs(pinned_cert_path().read_text())
    return [
        _line("open", view_link(client.address, reply.code)),
        _line("good until", f"{ends}, for one browser"),
        _line("certificate", f"SHA-256 {pinned}"),
    ]


def _view_code() -> ViewCodeReply:
    with steps_for(state_layout(), LastReply(), load_config) as steps:
        try:
            return steps.run(VIEW_CODE, ViewCodeRequest())
        except HubRefusedError as error:
            if error.code is RefusalCode.NOT_SERVED:
                # A hub older than this machine has no such step (D8).
                raise HubRefusedError(HUB_OLDER_MESSAGE, error.code) from error
            raise


def _sign_out_all() -> int:
    with steps_for(state_layout(), LastReply(), load_config) as steps:
        reply = steps.run(VIEW_SIGN_OUT_ALL, ViewSignOutAllRequest())
    sys.stdout.write(f"{reply.signed_out}\n")
    return EXIT_OK


def run_view(
    parser: argparse.ArgumentParser,
    arguments: argparse.Namespace,
    open_link: LinkOpener = webbrowser.open,
) -> int:
    """Run `view`; a usage error exits 2 through ``parser``."""
    if arguments.sign_out_all:
        if arguments.no_open or arguments.port is not None:
            parser.error(SIGN_OUT_FLAG_ALONE)
        return _sign_out_all()
    client = joined()
    if client is None:
        return serve_loopback(
            state_layout(), arguments.port, open_link, no_open=arguments.no_open
        )
    if arguments.port is not None:
        sys.stderr.write(f"error: {PORT_ON_A_JOINED_MACHINE}\n")
        return EXIT_REJECTED
    reply = _view_code()
    sys.stdout.write("\n".join(_joined_lines(client, reply)) + "\n")
    if not arguments.no_open:
        open_link(view_link(client.address, reply.code))
    return EXIT_OK
