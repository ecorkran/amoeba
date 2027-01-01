"""The page's calls on mandates, through the hub's page door (slice 325, D3)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest
from store.question_support import MEMBER_ID
from store.table_rows import all_rows
from store.user_message_support import beat

from amoeba.operations.page_calls import GIVE_MANDATE
from amoeba.store.checkouts import insert_checkout
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import get_session
from amoeba.store.vocabulary import ReportSource, SessionState
from amoeba.wire.protocol import RefusalCode, RefusedReply
from hub.call_support import NOW, result_of
from hub.page_rig import Page, open_page
from hub.view_support import COOKIE_NAME, HOST, own_headers

SESSION = "1" * 32
SENTENCE = (
    "Carry on with initiative 320: each slice end to end, to the last merge. "
    "Stop before 328."
)


@pytest.fixture
def page(tmp_path: Path) -> Iterator[Page]:
    """A page over a hub with a session on ``beta``, whose hook reports."""
    with open_page(tmp_path) as opened:
        store = opened.rig.store
        store.act_as(opened.rig.beta)
        with store.write() as transaction:
            beat(transaction, SESSION, member_id=MEMBER_ID, now=NOW)
            session = get_session(transaction, SESSION)
            assert session is not None
            add_report(
                transaction,
                session,
                state=SessionState.WAITING,
                line=None,
                source=ReportSource.HOOK,
                hook_order=1,
                conversation_id="conversation-1",
                now=NOW,
            )
            insert_checkout(
                transaction,
                member_id=MEMBER_ID,
                cf_project_id="cf-a",
                path="/work/a",
                wake_command=None,
                now=NOW,
            )
        yield opened


def _picked() -> dict[str, Any]:
    return {
        "session": SESSION,
        "initiative": 320,
        "order": "slices",
        "stops": [{"slice": 328}],
        "key": str(uuid4()),
    }


def test_given_pressed_again_listed_and_stopped(page: Page) -> None:
    picked = _picked()

    first = page.done(GIVE_MANDATE, picked)
    again = page.done(GIVE_MANDATE, picked)

    assert (first["outcome"], again) == ("given", first)
    assert (first["message"]["text"], first["message"]["machine"]) == (SENTENCE, "beta")
    rows = all_rows(page.rig.store)
    counts = [len(rows[name]) for name in ("said_records", "mandates", "messages")]
    assert counts == [1, 1, 1]
    listed = page.done("list", {"subject": "mandates"})
    assert listed["mandates"] == [first["mandate"]]
    (written,) = page.done("session", {"session": SESSION})["messages"]
    assert written["mandate"] == first["mandate"]["mandate"]

    stopped = page.done("carry_stop", {"mandate": 1})

    assert (stopped["outcome"], stopped["mandate"]["ended_via"]) == ("stopped", "page")
    assert page.done("list", {"subject": "mandates"})["mandates"] == []


def test_another_site_or_no_sign_in_is_refused_and_writes_nothing(page: Page) -> None:
    before = all_rows(page.rig.store)
    cookie = {"Cookie": f"{COOKIE_NAME}={page.cookie}", "Host": HOST}
    cases = [
        ({**cookie, "Origin": "https://elsewhere.example"}, RefusalCode.WRONG_ORIGIN),
        (own_headers(), RefusalCode.SIGNED_OUT),
    ]

    for headers, code in cases:
        reply = result_of(page.post(GIVE_MANDATE, _picked(), headers))
        assert isinstance(reply, RefusedReply)
        assert reply.code is code

    assert all_rows(page.rig.store) == before
