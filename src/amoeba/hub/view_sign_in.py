"""The page's sign-in: the own-page check, the cookie and ``POST /view/sign-in``
(slice 380, D2, D3).

``handle_sign_in`` is a plain function the route runs in a worker thread, as
``handle_join`` is, so it is tested with no network. A failure is a reply. Every
refused code is one ``sign_in_refused`` whatever the cause; the log has the cause. No
log line, refusal or row holds a code or a cookie value: the store keeps hashes.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Final

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from amoeba.config.user_config import UserConfig
from amoeba.hub.call_refusals import CallReply, Refuser
from amoeba.hub.calls import CALL_ORDER, lookup_header
from amoeba.store.machines import hash_token
from amoeba.store.store import Store
from amoeba.store.view_sign_ins import (
    CodeMiss,
    find_code,
    insert_sign_in,
    new_secret,
    spend_code,
)
from amoeba.wire.protocol import (
    DONE_STATUS,
    MAX_CALL_BYTES,
    VIEW_COOKIE_PATH,
    VIEW_COOKIE_STEM,
    RefusalCode,
    done_reply,
)

LOGGER: Final = logging.getLogger(__name__)

HEADER_ORIGIN: Final = "Origin"
HEADER_HOST: Final = "Host"
HEADER_COOKIE: Final = "Cookie"
HEADER_SET_COOKIE: Final = "Set-Cookie"
HTTPS: Final = "https"
HTTP: Final = "http"
#: The port a URL names when it names none, by scheme.
DEFAULT_PORTS: Final = {HTTPS: "443", HTTP: "80"}
SECONDS_PER_HOUR: Final = 3600
#: A code is 43 characters; a longer one is not one of ours.
MAX_CODE_LENGTH: Final = 256

SIGN_IN_REFUSED_MESSAGE: Final = (
    "the hub did not accept the code: it has expired, was already used, or is wrong. "
    "Run `amoeba view` again for a new link."
)
WRONG_ORIGIN_MESSAGE: Final = (
    "the request did not come from this page: Origin must be the address the page "
    "was loaded from"
)


@dataclass(frozen=True)
class ViewPost:
    """One ``POST`` under ``/view/`` as the web app received it."""

    #: Header names as received; looked up case-insensitively.
    headers: Mapping[str, str]
    body: bytes
    peer: str


class SignInRequest(BaseModel):
    """``{"code": ...}``; a refused body quotes nothing of what was sent."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    code: str = Field(min_length=1, max_length=MAX_CODE_LENGTH)


def refuse_wrong_origin(
    headers: Mapping[str, str], scheme: str, refuser: Refuser
) -> CallReply | None:
    """The reply for a ``POST`` whose ``Origin`` is not ``<scheme>://<Host>``, or
    ``None`` when it is. Every ``POST`` under ``/view/`` calls this first (D3)."""
    origin = lookup_header(headers, HEADER_ORIGIN)
    host = lookup_header(headers, HEADER_HOST)
    if origin is not None and host is not None:
        if origin.lower() == f"{scheme}://{host}".lower():
            return None
    return refuser.refuse(RefusalCode.WRONG_ORIGIN, WRONG_ORIGIN_MESSAGE)


def cookie_name(host: str, scheme: str) -> str:
    """``amoeba_view_<port>``: the port in ``Host``, the scheme's default when none."""
    _, separator, tail = host.rpartition(":")
    port = tail if separator and tail.isdigit() else DEFAULT_PORTS[scheme]
    return f"{VIEW_COOKIE_STEM}{port}"


def cookie_header(value: str, hours: int, host: str, scheme: str) -> str:
    """The ``Set-Cookie`` value of D3. ``Secure`` only on https: Safari keeps no
    secure cookie from plain ``http://127.0.0.1``."""
    parts = [
        f"{cookie_name(host, scheme)}={value}",
        "HttpOnly",
        "SameSite=Strict",
        f"Path={VIEW_COOKIE_PATH}",
        f"Max-Age={hours * SECONDS_PER_HOUR}",
    ]
    if scheme == HTTPS:
        parts.append("Secure")
    return "; ".join(parts)


def cookie_value(headers: Mapping[str, str], scheme: str) -> str | None:
    """The page's cookie as the request carries it, or ``None``."""
    host = lookup_header(headers, HEADER_HOST)
    sent = lookup_header(headers, HEADER_COOKIE)
    if host is None or sent is None:
        return None
    name = cookie_name(host, scheme)
    for pair in sent.split(";"):
        key, separator, value = pair.strip().partition("=")
        if separator and key == name and value:
            return value
    return None


def _parse(post: ViewPost) -> SignInRequest | None:
    if len(post.body) > MAX_CALL_BYTES:
        return None
    try:
        return SignInRequest.model_validate_json(post.body)
    except ValidationError:
        # Not a sign-in request: refused as malformed with a fixed message.
        return None


def _refuse(refuser: Refuser, cause: str) -> CallReply:
    return refuser.refuse(
        RefusalCode.SIGN_IN_REFUSED, SIGN_IN_REFUSED_MESSAGE, cause=cause
    )


def _signed_in(post: ViewPost, scheme: str, cookie: str, hours: int) -> CallReply:
    host = lookup_header(post.headers, HEADER_HOST)
    if host is None:
        raise AssertionError("the origin check passed with no Host")
    return CallReply(
        DONE_STATUS,
        done_reply({}),
        {HEADER_SET_COOKIE: cookie_header(cookie, hours, host, scheme)},
    )


def handle_sign_in(  # noqa: PLR0913 - the hub's and the loopback server's edges
    post: ViewPost,
    *,
    scheme: str,
    open_read_store: Callable[[], Store],
    open_write_store: Callable[[], Store],
    clock: Callable[[], datetime],
    load_config: Callable[[], UserConfig],
) -> CallReply:
    """Serve one sign-in; a failure is a reply.

    Order (D2): the origin; the body; a look at the code on a read-only connection (a
    miss is refused with no lock taken); the config (a failure is ``hub_error`` and
    spends nothing); then the write store, ``CALL_ORDER``, and in one write
    transaction the code is read again, deleted, and the sign-in inserted. An
    exception rolls the transaction back, so the code is not spent.
    """
    refuser = Refuser(clock, post.peer)
    wrong_origin = refuse_wrong_origin(post.headers, scheme, refuser)
    if wrong_origin is not None:
        return wrong_origin
    request = _parse(post)
    if request is None:
        return refuser.refuse(
            RefusalCode.MALFORMED_CALL, 'the body must be {"code": "<the code>"}'
        )
    code_hash = hash_token(request.code)
    try:
        with open_read_store() as reading, reading.read() as transaction:
            found = find_code(transaction, code_hash, clock())
        if isinstance(found, CodeMiss):
            return _refuse(refuser, found.value)
        hours = load_config().view_sign_in_hours
        cookie = new_secret()
        with open_write_store() as writing, CALL_ORDER, writing.write() as transaction:
            now = clock()
            owner_id = spend_code(transaction, code_hash, now)
            if owner_id is not None:
                insert_sign_in(transaction, hash_token(cookie), owner_id, now, hours)
    except Exception as error:  # noqa: BLE001 - the page's boundary for a sign-in
        return refuser.for_exception(error, None)
    if owner_id is None:
        # Spent by another browser between the look and the lock.
        return _refuse(refuser, CodeMiss.NO_SUCH_CODE.value)
    LOGGER.info("signed in %s peer=%s", clock().isoformat(), post.peer)
    return _signed_in(post, scheme, cookie, hours)
