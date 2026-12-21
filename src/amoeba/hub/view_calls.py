"""``POST /view/call/{name}``: one page read (slice 380, D3, D4, D5, D6).

A plain function the web app runs in a worker thread, as ``handle_call`` is. The gate,
in order: the request's origin; the list of what a page may reach (refused before the
store is read); one fresh read connection, used for the cookie and for the read and
closed in every case; the cookie. A machine's token in ``Authorization`` is ignored:
the cookie is the one credential here. Every reply, done or refused, carries the hub's
clock in ``Amoeba-Hub-Time``, which the page works every age out from.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Final

from amoeba.config.user_config import UserConfig
from amoeba.hub.call_refusals import CallReply, Refuser
from amoeba.hub.view_sign_in import (
    ViewPost,
    cookie_value,
    refuse_wrong_origin,
)
from amoeba.operations.page_calls import is_page_call, run_page_call
from amoeba.operations.served import result_document
from amoeba.operations.served_types import ServedEdges
from amoeba.store.machines import hash_token
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store
from amoeba.store.view_sign_ins import find_sign_in
from amoeba.wire.protocol import (
    DOCUMENT_KEY,
    DONE_STATUS,
    HEADER_HUB_TIME,
    MAX_CALL_BYTES,
    RefusalCode,
    done_reply,
)

SIGNED_OUT_MESSAGE: Final = (
    "this browser is not signed in, or its sign-in has ended: run `amoeba view` "
    "for a new link"
)


@dataclass(frozen=True)
class PageEdges:
    """What one page read needs from outside: the scheme the page was served on, how
    to open a connection that cannot write, the clock, the config and the door
    version."""

    scheme: str
    open_read_store: Callable[[], Store]
    clock: Callable[[], datetime]
    load_config: Callable[[], UserConfig]
    door_version: int


def handle_page_call(name: str, post: ViewPost, edges: PageEdges) -> CallReply:
    """Serve one page read; a failure is a reply that carries the hub's time."""
    reply = _serve(name, post, edges)
    stamp = encode_timestamp(edges.clock())
    return replace(reply, headers={**reply.headers, HEADER_HUB_TIME: stamp})


def _document_of(body: bytes) -> object:
    """The ``document`` of the body, or ``None`` for a body that has none."""
    if len(body) > MAX_CALL_BYTES:
        return None
    try:
        parsed: object = json.loads(body)
    except ValueError:
        # Not JSON: the call has no document, so it is refused as not served.
        return None
    if isinstance(parsed, dict):
        return parsed.get(DOCUMENT_KEY)  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
    return None


def _serve(name: str, post: ViewPost, edges: PageEdges) -> CallReply:
    refuser = Refuser(edges.clock, post.peer)
    wrong_origin = refuse_wrong_origin(post.headers, edges.scheme, refuser)
    if wrong_origin is not None:
        return wrong_origin
    document = _document_of(post.body)
    if not is_page_call(name, document):
        return refuser.refuse(
            RefusalCode.NOT_SERVED, f"{name} is not served to the page"
        )
    try:
        with edges.open_read_store() as store:
            return _read(name, document, post, store, refuser, edges)
    except Exception as error:  # noqa: BLE001 - the page's boundary for a read
        return refuser.for_exception(error, None)


def _read(
    name: str,
    document: object,
    post: ViewPost,
    store: Store,
    refuser: Refuser,
    edges: PageEdges,
) -> CallReply:
    owner_id = _signed_in_owner(post, edges.scheme, store, edges.clock())
    if owner_id is None:
        return refuser.refuse(RefusalCode.SIGNED_OUT, SIGNED_OUT_MESSAGE)
    store.act_as_owner(owner_id)
    served = ServedEdges(edges.clock, edges.load_config, edges.door_version)
    result = run_page_call(name, store, document, served)
    return CallReply(DONE_STATUS, done_reply(result_document(result)))


def _signed_in_owner(
    post: ViewPost, scheme: str, store: Store, now: datetime
) -> int | None:
    """The owner of the cookie's sign-in, or ``None`` for no cookie or one that is
    unknown, expired or ended. Writes nothing."""
    value = cookie_value(post.headers, scheme)
    if value is None:
        return None
    with store.read() as transaction:
        return find_sign_in(transaction, hash_token(value), now)
