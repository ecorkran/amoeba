"""The page's ``activity``, ``mark_read`` and ``list programs`` (slice 384, D4, D7)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast
from uuid import uuid4

import pytest
from store.activity_recent import seed_recent

from amoeba.hub.calls import CALL_ORDER
from amoeba.operations.activity import ACTIVITY_PAGE_SIZE
from amoeba.wire.protocol import DoneReply, RefusalCode
from hub.call_support import ALPHA_TOKEN, result_of
from hub.in_process_hub import InProcessHub
from hub.view_http import ViewClient
from hub.view_support import make_sign_in

UNREAD = {"unread": True}


class ActivityPage:
    """A signed-in browser of a hub with recent activity."""

    def __init__(self, hub: InProcessHub) -> None:
        self.hub = hub
        self.browser = ViewClient(hub)
        self.cookie = make_sign_in(hub.rig, now=hub.rig.clock())

    def read(self, name: str, document: object) -> dict[str, Any]:
        return self.browser.read(name, document, self.cookie).done().result

    def door(self, name: str, document: object) -> dict[str, Any]:
        """What a machine gets, without the ``work`` every reply to one has."""
        done = result_of(self.hub.rig.call(name, document, call_id=uuid4().hex))
        assert isinstance(done, DoneReply), done
        return {key: value for key, value in done.result.items() if key != "work"}

    def unread(self) -> list[int]:
        """The answers ``amoeba decisions`` lists from the marker."""
        decisions = self.door("decisions", {})
        records = cast("list[dict[str, Any]]", decisions["records"])
        return sorted(record["seq"] for record in records)


@pytest.fixture
def page(tmp_path: Path) -> Iterator[ActivityPage]:
    with InProcessHub(tmp_path, seeded=False) as hub:
        hub.rig.clock_now = datetime.now(UTC)
        alpha = hub.rig.machine(ALPHA_TOKEN)
        assert alpha is not None
        with hub.rig.open_store() as store:
            store.act_as(alpha)
            seed_recent(store)
        yield ActivityPage(hub)


@pytest.mark.parametrize(
    "document",
    [{}, UNREAD, {"kind": "note"}, {"record": "request:ask-1"}, {"kind": "nothing"}],
)
def test_the_page_reads_a_machines_document_while_the_call_order_is_held(
    page: ActivityPage, document: dict[str, object]
) -> None:
    with CALL_ORDER:
        read = page.read("activity", document)

    assert read == page.door("activity", document)


def test_the_page_follows_next_to_the_end(page: ActivityPage) -> None:
    first = page.read("activity", {})
    second = page.read("activity", {"before": first["next"]})

    assert len(first["lines"]) == ACTIVITY_PAGE_SIZE
    assert second["lines"][-1]["event"] == "request_sent"
    assert second["next"] is None


@pytest.mark.parametrize("document", [{"kind": 7}, {"whatever": 1}, [], None])
def test_a_malformed_activity_is_rejected_by_the_operation(
    page: ActivityPage, document: object
) -> None:
    result = page.read("activity", document)

    assert (result["outcome"], result["rejection"]) == ("rejected", "malformed")


def test_mark_read_moves_the_marker_decisions_starts_from(page: ActivityPage) -> None:
    unread = page.read("activity", UNREAD)
    assert page.unread() == [1, 2]
    assert (unread["unread_count"], unread["read_through"]) == (2, 2)

    through = {"through": unread["read_through"]}
    moved = page.read("mark_read", through)
    again = page.read("mark_read", through)

    assert (moved["outcome"], moved["current"]) == ("moved", 2)
    assert again["outcome"] == "unchanged"
    assert page.unread() == []
    left = page.read("activity", UNREAD)
    assert (left["lines"], left["unread_count"], left["read_through"]) == ([], 0, None)


def test_a_foreign_origin_or_no_cookie_leaves_the_marker(page: ActivityPage) -> None:
    through = {"through": 2}
    foreign = {**page.browser.own(page.cookie), "Origin": "https://elsewhere.example"}

    refusals = [
        page.browser.read("mark_read", through, page.cookie, foreign).refusal().code,
        page.browser.read("mark_read", through, None).refusal().code,
    ]

    assert refusals == [RefusalCode.WRONG_ORIGIN, RefusalCode.SIGNED_OUT]
    assert page.unread() == [1, 2]


def test_marking_past_the_last_answer_is_a_done_reply_that_says_so(
    page: ActivityPage,
) -> None:
    """What a page left open sends after the store was restored from a backup."""
    rejected = page.read("mark_read", {"through": 9})

    assert (rejected["outcome"], rejected["rejection"]) == (
        "rejected",
        "beyond_last_record",
    )
    unread = page.read("activity", UNREAD)
    assert (unread["unread_count"], unread["read_through"]) == (2, 2)
    assert (
        page.read("mark_read", {"through": unread["read_through"]})["outcome"]
        == "moved"
    )


@pytest.mark.parametrize("subject", ["programs", "program"])
def test_the_page_lists_the_programs_and_their_members(
    page: ActivityPage, subject: str
) -> None:
    document = {"subject": subject}

    listed = page.read("list", document)

    assert listed == page.door("list", document)
    assert all(program["members"] for program in listed["programs"])


@pytest.mark.parametrize(
    "extra",
    [
        {"program": "tools"},
        {"all": False},
        {"all": 1},
        {"all": True, "program": "tools"},
    ],
)
def test_list_programs_takes_no_other_key_than_all_true(
    page: ActivityPage, extra: dict[str, object]
) -> None:
    answer = page.browser.read("list", {"subject": "programs", **extra}, page.cookie)

    assert answer.refusal().code is RefusalCode.NOT_SERVED
