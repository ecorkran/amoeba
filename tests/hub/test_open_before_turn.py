"""A call opens the hub's store before it waits its turn: opening reads the whole
schema, and under ``CALL_ORDER`` every other call would wait for it."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import pytest

from amoeba.config.home import StateLayout
from amoeba.hub.adoption import adoption_paths
from amoeba.hub.calls import CALL_ORDER, handle_call
from amoeba.hub.store_open import open_hub_store
from amoeba.operations.page_calls import WRITE_TO_SESSION
from amoeba.store.store import Store
from amoeba.wire.protocol import DoneReply
from hub import page_rig
from hub.call_support import ALPHA_TOKEN, build_rig, make_request, result_of


class _Opener:
    """Opens the store, and notes whether a call had its turn at that moment."""

    def __init__(self) -> None:
        self.in_turn: list[bool] = []

    def __call__(self, layout: StateLayout) -> Store:
        self.in_turn.append(CALL_ORDER.locked())
        return open_hub_store(layout)


def test_a_machines_call_opens_the_store_before_its_turn(tmp_path: Path) -> None:
    rig = build_rig(tmp_path)
    opener = _Opener()

    reply = handle_call(
        make_request("hello", {}, ALPHA_TOKEN, "c1"),
        open_store=lambda: opener(rig.layout),
        clock=rig.clock,
        load_config=rig.config,
        adoption=adoption_paths(rig.layout),
    )

    assert isinstance(result_of(reply), DoneReply)
    assert opener.in_turn == [False]


def test_a_pages_write_opens_the_store_before_its_turn(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    opener = _Opener()
    document = {
        "session": "1" * 32,
        "text": "Friday",
        "question": "now or Friday?",
        "key": str(uuid4()),
    }
    with page_rig.open_page(tmp_path) as page:
        monkeypatch.setattr(page_rig, "open_hub_store", opener)
        page.done(WRITE_TO_SESSION, document)

    assert opener.in_turn == [False]
