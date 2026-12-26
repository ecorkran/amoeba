"""The four routes of the browser door (slice 380, D2, D4, API Contracts).

``GET /view/`` and ``GET /view/assets/...`` serve the page's files. ``POST
/view/sign-in`` runs the sign-in exchange in the shared worker pool, as calls do.
``POST /view/call/{name}`` runs a page's call, a read or a write, under its own limiter:
at most ``PAGE_READ_THREADS`` at once, and one that gets no place within
``PAGE_READ_WAIT_SECONDS`` is a ``hub_error`` saying the hub is busy, so a page that
polls cannot take every thread the door's calls need. Both ``POST``s refuse a
missing, invalid or over-long ``Content-Length`` before reading the body, and every
reply to one carries ``no-store``.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import Final

import anyio
import anyio.to_thread
from starlette.requests import Request
from starlette.responses import Response
from starlette.routing import Route

from amoeba.config.user_config import UserConfig
from amoeba.hub.app import declared_length, peer_of, response_of
from amoeba.hub.call_refusals import CallReply, Refuser
from amoeba.hub.view_calls import PageEdges, handle_page_call
from amoeba.hub.view_page import PAGE_DIRECTORY, POST_HEADERS, PageFiles
from amoeba.hub.view_sign_in import ViewPost, handle_sign_in
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store
from amoeba.wire.protocol import (
    HEADER_HUB_TIME,
    MAX_CALL_BYTES,
    VIEW_ASSETS_PATH_PREFIX,
    VIEW_CALL_PATH_PREFIX,
    VIEW_PATH,
    VIEW_SIGN_IN_PATH,
    RefusalCode,
)

#: Page calls at once, and how long one waits for a place before it is refused.
PAGE_READ_THREADS: Final = 4
PAGE_READ_WAIT_SECONDS: Final = 5.0

BUSY_MESSAGE: Final = (
    "the hub is busy with other page calls: wait a moment, then try again"
)

type SignInHandler = Callable[[ViewPost], CallReply]
type PageCallHandler = Callable[[str, ViewPost], CallReply]


@dataclass(frozen=True)
class ViewHandlers:
    """What the routes run: the exchange, a call, the files and the read limits."""

    sign_in: SignInHandler
    call: PageCallHandler
    files: PageFiles
    read_threads: int = PAGE_READ_THREADS
    read_wait_seconds: float = PAGE_READ_WAIT_SECONDS


def view_handlers(  # noqa: PLR0913 - the hub's edges, once
    *,
    open_read_store: Callable[[], Store],
    open_write_store: Callable[[], Store],
    clock: Callable[[], datetime],
    load_config: Callable[[], UserConfig],
    door_version: int,
    scheme: str,
    page_directory: Path = PAGE_DIRECTORY,
    read_wait_seconds: float = PAGE_READ_WAIT_SECONDS,
) -> ViewHandlers:
    """The handlers of the hub (``https``) or of the loopback server (``http``)."""
    edges = PageEdges(
        scheme, open_read_store, open_write_store, clock, load_config, door_version
    )
    return ViewHandlers(
        sign_in=partial(
            handle_sign_in,
            scheme=scheme,
            open_read_store=open_read_store,
            open_write_store=open_write_store,
            clock=clock,
            load_config=load_config,
        ),
        call=partial(handle_page_call, edges=edges),
        files=PageFiles(page_directory),
        read_wait_seconds=read_wait_seconds,
    )


def view_routes(
    handlers: ViewHandlers, clock: Callable[[], datetime], door_version: int
) -> list[Route]:
    """The four routes, to mount on the hub's app."""
    # Shared by every page call, so the limit holds across requests.
    limiter = anyio.CapacityLimiter(handlers.read_threads)

    def own_reply(reply: CallReply) -> Response:
        return response_of(
            replace(reply, headers={**POST_HEADERS, **reply.headers}), door_version
        )

    async def post_of(request: Request, what: str) -> ViewPost | Response:
        """The request as a ``ViewPost``, or the refusal for a bad length."""
        peer = peer_of(request)
        length = declared_length(request)
        if length is None or length > MAX_CALL_BYTES:
            refused = Refuser(clock, peer).refuse(
                RefusalCode.MALFORMED_CALL,
                f"{what} needs a Content-Length of at most {MAX_CALL_BYTES} bytes",
            )
            return own_reply(refused)
        return ViewPost(
            headers=dict(request.headers), body=await request.body(), peer=peer
        )

    async def sign_in(request: Request) -> Response:
        post = await post_of(request, "a sign-in")
        if isinstance(post, Response):
            return post
        return own_reply(await anyio.to_thread.run_sync(handlers.sign_in, post))

    async def view_call(request: Request) -> Response:
        post = await post_of(request, "a page call")
        if isinstance(post, Response):
            return post
        name = request.path_params["name"]
        try:
            with anyio.fail_after(handlers.read_wait_seconds):
                await limiter.acquire()
        except TimeoutError:
            return own_reply(_busy(clock, post.peer))
        try:
            reply = await anyio.to_thread.run_sync(handlers.call, name, post)
        finally:
            limiter.release()
        return own_reply(reply)

    async def index(_request: Request) -> Response:
        return handlers.files.index()

    async def asset(request: Request) -> Response:
        return handlers.files.asset(request.path_params["name"])

    return [
        Route(VIEW_PATH, index, methods=["GET"]),
        Route(f"{VIEW_ASSETS_PATH_PREFIX}{{name:path}}", asset, methods=["GET"]),
        Route(VIEW_SIGN_IN_PATH, sign_in, methods=["POST"]),
        Route(f"{VIEW_CALL_PATH_PREFIX}{{name}}", view_call, methods=["POST"]),
    ]


def _busy(clock: Callable[[], datetime], peer: str) -> CallReply:
    """A refused call that carries the hub's time, as every reply to one does."""
    refused = Refuser(clock, peer).refuse(RefusalCode.HUB_ERROR, BUSY_MESSAGE)
    stamp = encode_timestamp(clock())
    return replace(refused, headers={**refused.headers, HEADER_HUB_TIME: stamp})
