"""The page's calls to write to a session, through the hub's page door (slice 386)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import cast
from uuid import uuid4

import pytest
from store.question_support import MEMBER_ID
from store.table_rows import all_rows
from store.user_message_support import beat

from amoeba.config.user_config import ConfigError, UserConfig
from amoeba.hub.view_calls import PageEdges, handle_page_call
from amoeba.hub.view_sign_in import ViewPost
from amoeba.operations.page_calls import CANCEL_MESSAGE, WRITE_TO_SESSION
from amoeba.store.store import Store
from amoeba.wire.protocol import DoneReply, RefusalCode, RefusedReply
from amoeba.wire.times import DOOR_VERSION
from hub.call_support import NOW, result_of
from hub.page_rig import Page, open_page
from hub.view_support import COOKIE_NAME, HOST, PEER, SCHEME, own_headers

SESSION = "1" * 32


@pytest.fixture
def page(tmp_path: Path) -> Iterator[Page]:
    with open_page(tmp_path) as opened:
        store = opened.rig.store
        store.act_as(opened.rig.beta)
        with store.write() as transaction:
            beat(transaction, SESSION, member_id=MEMBER_ID, now=NOW)
        yield opened


def _document() -> dict[str, object]:
    return {
        "session": SESSION,
        "text": "Friday",
        "question": "now or Friday?",
        "key": str(uuid4()),
    }


def test_a_message_is_sent_to_a_session_on_another_machine_and_cancelled(
    page: Page,
) -> None:
    sent = page.done(WRITE_TO_SESSION, _document())

    assert sent["outcome"] == "sent"
    message = sent["message"]
    assert (message["id"], message["machine"]) == ("user:1", "beta")
    assert (message["session_id"], message["state"]) == (SESSION, "open")

    cancelled = page.done(CANCEL_MESSAGE, {"id": message["id"]})

    assert (cancelled["outcome"], cancelled["message"]["state"]) == (
        "cancelled",
        "cancelled",
    )
    assert page.opened == {"read": 0, "write": 2}


def test_another_machine_reads_the_record_by_its_number(page: Page) -> None:
    page.done(WRITE_TO_SESSION, _document())
    reply = result_of(page.hub.call("said", {"number": 1}))

    assert isinstance(reply, DoneReply), reply
    record = cast("dict[str, object]", reply.result["record"])
    assert (record["text"], record["question"]) == ("Friday", "now or Friday?")
    assert (record["source"], record["machine"]) == ("page", None)


@pytest.mark.parametrize("name", [WRITE_TO_SESSION, CANCEL_MESSAGE])
def test_another_site_or_no_sign_in_is_refused_and_writes_nothing(
    page: Page, name: str
) -> None:
    page.done(WRITE_TO_SESSION, _document())
    document = _document() if name == WRITE_TO_SESSION else {"id": "user:1"}
    before = all_rows(page.rig.store)
    cookie = {"Cookie": f"{COOKIE_NAME}={page.cookie}", "Host": HOST}
    cases = [
        ({**cookie, "Origin": "https://elsewhere.example"}, RefusalCode.WRONG_ORIGIN),
        (cookie, RefusalCode.WRONG_ORIGIN),
        (own_headers(), RefusalCode.SIGNED_OUT),
        (own_headers(Cookie=f"{COOKIE_NAME}=unknown"), RefusalCode.SIGNED_OUT),
    ]

    for headers, code in cases:
        reply = result_of(page.post(name, document, headers))
        assert isinstance(reply, RefusedReply)
        assert reply.code is code

    assert all_rows(page.rig.store) == before


@pytest.mark.parametrize("name", [WRITE_TO_SESSION, CANCEL_MESSAGE])
def test_a_config_that_does_not_load_is_told_before_the_store_is_opened(
    page: Page, name: str
) -> None:
    def no_config() -> UserConfig:
        raise ConfigError("config.yaml: no such file")

    def no_store() -> Store:
        raise AssertionError("the store was opened before the config was loaded")

    edges = PageEdges(
        SCHEME, no_store, no_store, page.hub.clock, no_config, DOOR_VERSION
    )
    post = ViewPost(
        headers=own_headers(Cookie=f"{COOKIE_NAME}={page.cookie}"),
        body=b'{"document": {}}',
        peer=PEER,
    )

    reply = result_of(handle_page_call(name, post, edges))

    assert isinstance(reply, RefusedReply)
    assert reply.code is RefusalCode.HUB_ERROR
