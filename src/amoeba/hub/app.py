"""The hub's web app: ``POST /call/{name}`` (slice 260, D14).

The handler refuses a body with no valid length, or one over ``MAX_CALL_BYTES``,
before reading it. Otherwise it reads the body and runs ``handle_call`` in a worker
thread through ``anyio``, so no store call runs on the event loop. A second route,
``POST /adopt/store``, is the adoption upload (slice 264, ``hub/upload.py``). A third,
``POST /join``, is the join exchange (slice 270, ``hub/join_exchange.py``), the one
route that takes no token. The browser door's routes (slice 380) are built in
``hub/view_routes.py`` and mounted here. Every reply carries ``Amoeba-Door-Version``.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Sequence
from datetime import datetime
from typing import Final

import anyio.to_thread
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import Response
from starlette.routing import Route

from amoeba.hub.call_refusals import CallReply, Refuser
from amoeba.hub.calls import CallRequest
from amoeba.hub.join_exchange import JoinPost
from amoeba.wire.protocol import (
    ADOPT_UPLOAD_PATH,
    CALL_PATH_PREFIX,
    HEADER_DOOR_VERSION,
    JOIN_PATH,
    MAX_CALL_BYTES,
    RefusalCode,
)
from amoeba.wire.times import DOOR_VERSION

CONTENT_LENGTH: Final = "content-length"
JSON_TYPE: Final = "application/json"
#: Where the caller is unknown (a transport with no peer address).
UNKNOWN_PEER: Final = "unknown"

type CallHandler = Callable[[CallRequest], CallReply]
type JoinHandler = Callable[[JoinPost], CallReply]
#: The upload route (``hub/upload.py``): the one call whose body is not JSON.
type UploadRoute = Callable[[Request], Awaitable[Response]]


def declared_length(request: Request) -> int | None:
    """The body length the caller declared, or ``None`` when missing or invalid."""
    value = request.headers.get(CONTENT_LENGTH)
    if value is None or not value.isascii() or not value.isdigit():
        return None
    return int(value)


def peer_of(request: Request) -> str:
    client = request.client
    return UNKNOWN_PEER if client is None else f"{client.host}:{client.port}"


def response_of(reply: CallReply, door_version: int) -> Response:
    return Response(
        reply.body,
        status_code=reply.status,
        media_type=JSON_TYPE,
        headers={**reply.headers, HEADER_DOOR_VERSION: str(door_version)},
    )


def create_app(
    handle: CallHandler,
    clock: Callable[[], datetime],
    upload: UploadRoute,
    join: JoinHandler,
    view: Sequence[Route],
    door_version: int = DOOR_VERSION,
) -> Starlette:
    """The app that hands each call to ``handle`` in a worker thread, the adoption
    upload to ``upload`` and each join exchange to ``join`` (also in a worker). ``view``
    is the browser door's four routes (``hub/view_routes.py``, slice 380)."""

    async def call(request: Request) -> Response:
        peer = peer_of(request)
        length = declared_length(request)
        if length is None or length > MAX_CALL_BYTES:
            return response_of(
                Refuser(clock, peer).refuse(
                    RefusalCode.MALFORMED_CALL,
                    f"a call needs a Content-Length of at most {MAX_CALL_BYTES} bytes",
                ),
                door_version,
            )
        body = await request.body()
        name = request.path_params["name"]
        call_request = CallRequest(
            name=name, headers=dict(request.headers), body=body, peer=peer
        )
        reply = await anyio.to_thread.run_sync(handle, call_request)
        return response_of(reply, door_version)

    async def join_exchange(request: Request) -> Response:
        peer = peer_of(request)
        length = declared_length(request)
        if length is None or length > MAX_CALL_BYTES:
            return response_of(
                Refuser(clock, peer).refuse(
                    RefusalCode.MALFORMED_CALL,
                    f"a join needs a Content-Length of at most {MAX_CALL_BYTES} bytes",
                ),
                door_version,
            )
        post = JoinPost(
            headers=dict(request.headers), body=await request.body(), peer=peer
        )
        reply = await anyio.to_thread.run_sync(join, post)
        return response_of(reply, door_version)

    async def adopt_upload(request: Request) -> Response:
        # A function, because Starlette takes a callable object for an ASGI app.
        return await upload(request)

    return Starlette(
        routes=[
            Route(f"{CALL_PATH_PREFIX}{{name}}", call, methods=["POST"]),
            Route(ADOPT_UPLOAD_PATH, adopt_upload, methods=["POST"]),
            Route(JOIN_PATH, join_exchange, methods=["POST"]),
            *view,
        ]
    )
