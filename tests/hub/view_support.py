"""Shared pieces of the page's tests: a rig with a code or a sign-in in its store, and
the posts the page makes (slice 380)."""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from datetime import datetime, timedelta

from amoeba.hub.call_refusals import CallReply
from amoeba.hub.store_open import open_hub_store, open_hub_store_for_reading
from amoeba.hub.view_sign_in import ViewPost, cookie_name, handle_sign_in
from amoeba.store.machines import hash_token
from amoeba.store.store import Store
from amoeba.store.view_sign_ins import insert_code, insert_sign_in, new_secret
from hub.call_support import ALPHA_TOKEN, HubRig

SCHEME = "https"
HOST = "hub.example:8443"
ORIGIN = f"{SCHEME}://{HOST}"
PEER = "203.0.113.9:5000"
COOKIE_NAME = cookie_name(HOST, SCHEME)


def own_headers(**more: str) -> dict[str, str]:
    """The headers of a post from the page itself."""
    return {"Origin": ORIGIN, "Host": HOST, **more}


def make_code(rig: HubRig, now: datetime | None = None) -> str:
    """A code for the rig's owner, stored as its hash."""
    code = new_secret()
    with rig.open_store() as store:
        _act(rig, store)
        with store.write() as transaction:
            insert_code(transaction, hash_token(code), now or rig.clock())
    return code


def make_sign_in(rig: HubRig, *, now: datetime | None = None, hours: int = 1) -> str:
    """A sign-in for the rig's owner; the cookie value that holds it."""
    value = new_secret()
    with rig.open_store() as store:
        owner_id = _act(rig, store)
        with store.write() as transaction:
            insert_sign_in(
                transaction, hash_token(value), owner_id, now or rig.clock(), hours
            )
    return value


def _act(rig: HubRig, store: Store) -> int:
    machine = rig.machine(ALPHA_TOKEN)
    assert machine is not None
    store.act_as(machine)
    return machine.owner_id


def post_of(
    body: object, headers: Mapping[str, str] | None = None, *, raw: bytes | None = None
) -> ViewPost:
    return ViewPost(
        headers=own_headers() if headers is None else headers,
        body=json.dumps(body).encode() if raw is None else raw,
        peer=PEER,
    )


def sign_in(
    rig: HubRig,
    post: ViewPost,
    *,
    open_write_store: Callable[[], Store] | None = None,
) -> CallReply:
    """Run the exchange over the rig's store: reads on a read-only connection."""
    return handle_sign_in(
        post,
        scheme=SCHEME,
        open_read_store=lambda: open_hub_store_for_reading(rig.layout),
        open_write_store=open_write_store or (lambda: open_hub_store(rig.layout)),
        clock=rig.clock,
        load_config=lambda: rig.config(),
    )


def table_text(rig: HubRig, table: str) -> str:
    """Every row of one of the two view tables, as text, to look for a secret in."""
    queries = {
        "view_codes": "SELECT * FROM view_codes",
        "view_sign_ins": "SELECT * FROM view_sign_ins",
    }
    return str(rig.rows(queries[table]))


def minutes(count: int) -> timedelta:
    return timedelta(minutes=count)
