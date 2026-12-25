"""A signed-in page's writes over a hub rig (slice 383, D4)."""

from __future__ import annotations

import json
from collections.abc import Callable, Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, cast

from operations.work_support import CONFIG, Rig, key_n
from store.question_support import seed_members

from amoeba.hub.call_refusals import CallReply
from amoeba.hub.store_open import open_hub_store, open_hub_store_for_reading
from amoeba.hub.view_calls import PageEdges, handle_page_call
from amoeba.hub.view_sign_in import ViewPost
from amoeba.store.models import QuestionKey
from amoeba.store.store import Store
from amoeba.wire.protocol import DoneReply, RefusalCode, RefusedReply
from amoeba.wire.times import DOOR_VERSION
from hub.call_support import ALPHA_TOKEN, BETA_TOKEN, NOW, HubRig, build_rig, result_of
from hub.view_support import (
    COOKIE_NAME,
    PEER,
    SCHEME,
    make_sign_in,
    own_headers,
)

KEY = key_n(1)
NOW_TEXT = "2026-11-21T12:00:00+00:00"


class Page:
    """A signed-in page over a hub whose question ``KEY`` is on ``beta``."""

    def __init__(self, hub: HubRig, rig: Rig) -> None:
        self.hub = hub
        self.rig = rig
        self.cookie = make_sign_in(hub)
        #: How many times each store was opened, reading and writing.
        self.opened = {"read": 0, "write": 0}

    def _open(self, kind: str, opener: Callable[[], Store]) -> Callable[[], Store]:
        def opened() -> Store:
            self.opened[kind] += 1
            return opener()

        return opened

    def post(
        self, name: str, document: object, headers: dict[str, str] | None = None
    ) -> CallReply:
        sent = headers
        if sent is None:
            sent = own_headers(Cookie=f"{COOKIE_NAME}={self.cookie}")
        layout = self.hub.layout
        edges = PageEdges(
            scheme=SCHEME,
            open_read_store=self._open(
                "read", lambda: open_hub_store_for_reading(layout)
            ),
            open_write_store=self._open("write", lambda: open_hub_store(layout)),
            clock=self.hub.clock,
            load_config=lambda: CONFIG,
            door_version=DOOR_VERSION,
        )
        body = json.dumps({"document": document}).encode()
        return handle_page_call(
            name, ViewPost(headers=sent, body=body, peer=PEER), edges
        )

    def done(self, name: str, document: object) -> dict[str, Any]:
        reply = result_of(self.post(name, document))
        assert isinstance(reply, DoneReply), reply
        return cast("dict[str, Any]", reply.result)

    def refused(self, name: str, document: object) -> RefusalCode:
        reply = result_of(self.post(name, document))
        assert isinstance(reply, RefusedReply), reply
        return RefusalCode(reply.code)

    def kinds(self) -> list[tuple[str, str]]:
        """Each entry of the page's list, as its kind and its run."""
        entries = self.done("needs_you", {})["entries"]
        return [(entry["kind"], entry["run"]["run_id"]) for entry in entries]

    def records(self) -> list[list[tuple[object, ...]]]:
        """Every question and every answer, to compare before and after."""
        return [
            self.hub.rows("SELECT * FROM questions ORDER BY run_id, paused_at"),
            self.hub.rows("SELECT * FROM answers ORDER BY seq"),
        ]


def answer_document(key: QuestionKey = KEY, text: str = "300 lines") -> dict[str, str]:
    return {"run_id": key.run_id, "paused_at": key.paused_at, "text": text}


def dismiss_document(key: QuestionKey = KEY) -> dict[str, str]:
    return {"run_id": key.run_id, "paused_at": key.paused_at, "reason": "not now"}


@contextmanager
def open_page(root: Path) -> Generator[Page]:
    """A hub with two members, the rig that seeds it, and a page signed in to it."""
    hub = build_rig(root / "hub", seeded=False)
    alpha, beta = hub.machine(ALPHA_TOKEN), hub.machine(BETA_TOKEN)
    assert alpha is not None and beta is not None
    with hub.open_store() as store:
        store.act_as(alpha)
        seed_members(store)
        yield Page(hub, Rig(store, NOW, alpha, beta))
