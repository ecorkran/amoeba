"""``amoeba view`` on a machine with no hub: the page on loopback (slice 380, D1, D2).

The store is opened once, the socket bound before anything is printed, and the code
made in the local store like a hub's. The app is the browser door's four routes and
nothing else, served over plain ``http`` on ``127.0.0.1`` until Ctrl-C. Reads open the
store on a connection that cannot write; the sign-in, an answer and a dismissal open it
for writing, as the hub does. While it serves, ``LocalWork`` does the machine's work
(383 D8).
"""

from __future__ import annotations

import socket
import sys
from collections.abc import Callable
from contextlib import closing
from datetime import UTC, datetime
from functools import partial
from typing import Final

import anyio
import uvicorn
from starlette.applications import Starlette

from amoeba.cli.exit_codes import EXIT_OK
from amoeba.cli.view_work import LocalWork
from amoeba.config.home import StateLayout
from amoeba.hub.view_routes import view_handlers, view_routes
from amoeba.hub.view_sign_in import HTTP
from amoeba.operations.local_store import open_state_store, open_state_store_for_reading
from amoeba.operations.steps.dispatch import StepEdges
from amoeba.operations.steps.models_view import (
    VIEW_CODE,
    ViewCodeReply,
    ViewCodeRequest,
)
from amoeba.operations.store_steps import LocalSteps
from amoeba.wire.protocol import VIEW_PATH
from amoeba.wire.times import DOOR_VERSION
from amoeba.wiring import default_deps, load_config

LOOPBACK: Final = "127.0.0.1"
CODE_FRAGMENT: Final = "#code="
#: Asks the OS for any free port.
ANY_PORT: Final = 0
OWN_STORE_NOTE: Final = (
    "this page shows this machine's own store, served from this process only: "
    "press Ctrl-C to stop it"
)


class ViewServeError(Exception):
    """The loopback server cannot start; names the port."""


def _now() -> datetime:
    return datetime.now(UTC)


def _bind(port: int | None) -> socket.socket:
    """The bound, listening socket, before anything is printed or made."""
    wanted = ANY_PORT if port is None else port
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        listener.bind((LOOPBACK, wanted))
    except OSError as error:
        listener.close()
        raise ViewServeError(
            f"cannot serve on {LOOPBACK}:{wanted}: {error.strerror or error}"
        ) from error
    # Listening now, so a browser that connects between the printed link and
    # uvicorn's start waits in the backlog instead of being refused.
    listener.listen()
    return listener


def _app(layout: StateLayout) -> Starlette:
    handlers = view_handlers(
        open_read_store=partial(open_state_store_for_reading, layout),
        open_write_store=partial(open_state_store, layout),
        clock=_now,
        load_config=load_config,
        door_version=DOOR_VERSION,
        scheme=HTTP,
    )
    return Starlette(routes=view_routes(handlers, _now, DOOR_VERSION))


def _local_code(layout: StateLayout) -> ViewCodeReply:
    """``view_code`` on the local store, which this opens (and so names members and
    makes the machine ``local``) once."""
    with open_state_store(layout) as store:
        return LocalSteps(store, StepEdges(_now, load_config)).run(
            VIEW_CODE, ViewCodeRequest()
        )


def serve_loopback(
    layout: StateLayout,
    port: int | None,
    open_link: Callable[[str], object],
    *,
    no_open: bool,
) -> int:
    """Serve until Ctrl-C; exit 0 once the socket is closed.

    Raises:
        ViewServeError: The port cannot be bound; nothing was printed or made.
        HubHomeError: The home is a hub's.
        LocalStoreClosedError: This machine is joined, or its store was set aside.
    """
    listener = _bind(port)
    with closing(listener):
        reply = _local_code(layout)
        seconds = float(load_config().notify_poll_seconds)
        number = listener.getsockname()[1]
        link = f"http://{LOOPBACK}:{number}{VIEW_PATH}{CODE_FRAGMENT}{reply.code}"
        sys.stdout.write(f"open:         {link}\n{OWN_STORE_NOTE}\n")
        sys.stdout.flush()
        if not no_open:
            open_link(link)
        server = uvicorn.Server(
            uvicorn.Config(_app(layout), access_log=False, log_config=None)
        )
        with LocalWork(layout, partial(default_deps, layout), seconds):
            try:
                anyio.run(lambda: server.serve(sockets=[listener]))
            except KeyboardInterrupt:
                # Ctrl-C is how this server is stopped; uvicorn has drained its
                # connections and re-raises the signal once it is done.
                pass
    return EXIT_OK
