"""What an agent handed to the user and what Amoeba decided, read and marked on the page
in a real browser (slice 320). The page is ``alpha``'s."""

from __future__ import annotations

from collections.abc import Generator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Final

import pytest
from hub_fixture import FIRST, SECOND, FixtureHub, two_machine_hub
from playwright.sync_api import expect
from store.activity_cases import add_case
from store.activity_recent import seed_recent
from store.decision_support import CORE, LINT

from amoeba.store.case_values import CaseState
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store
from browser.conftest import ContextMaker
from browser.page_driving import open_link
from browser.page_support import view_link
from browser.test_activity_page import (
    everything,
    names_on_screen,
    open_activity,
    record_links,
    unread_part,
)

DECISION: Final = "Yes. Merge it <b>now</b> and go on with the next slice."
REASON: Final = "Only the PM can say which customer comes first."
#: The two answers of ``seed_recent`` and the decided case.
UNREAD: Final = 3
DECIDED: Final = "case:1"
LEFT: Final = "case:2"


@pytest.fixture
def judged(tmp_path: Path) -> Generator[FixtureHub]:
    """Two unread answers, a case Amoeba decided and one it left to the PM."""
    with two_machine_hub(tmp_path) as hub:
        hub.stop()
        hub.seed(_seed, FIRST)
        hub.start()
        yield hub


def _seed(store: Store) -> None:
    seed_recent(store)
    now = datetime.now(UTC)
    closes, expires = now + timedelta(days=7), now + timedelta(days=30)
    with store.write() as transaction:
        add_case(
            transaction,
            CaseState.SETTLED,
            now - timedelta(minutes=6),
            member=CORE,
            machine=FIRST,
            changed_at=now - timedelta(minutes=5),
            judged_at=encode_timestamp(now - timedelta(minutes=5)),
            decision=DECISION,
            decision_no=1,
            judge_by=now,
            closes_at=closes,
            expires_at=expires,
        )
        add_case(
            transaction,
            CaseState.FOR_PM,
            now - timedelta(minutes=4),
            member=LINT,
            machine=SECOND,
            decision=REASON,
            judge_by=now,
            closes_at=closes,
            expires_at=expires,
        )


def test_an_unread_case_opens_its_record_and_back_returns(
    judged: FixtureHub, make_context: ContextMaker
) -> None:
    page = open_link(make_context(), view_link(judged, FIRST))
    open_activity(page)
    expect(record_links(unread_part(page))).to_have_count(UNREAD)
    decided = unread_part(page).get_by_role("listitem").filter(has_text=DECISION)
    expect(decided).to_contain_text("Amoeba decided")

    record_links(unread_part(page)).filter(has_text="Amoeba decided").click()

    expect(page.get_by_text("Decided", exact=True)).to_be_visible()
    expect(page.get_by_text(DECISION)).to_be_visible()
    expect(page.get_by_text("Which one should I take?", exact=True)).to_be_visible()

    page.go_back()

    expect(record_links(unread_part(page))).to_have_count(UNREAD)


def test_marking_read_clears_the_cases_with_the_answers(
    judged: FixtureHub, make_context: ContextMaker
) -> None:
    assert _unread(judged) == (2, [1])
    page = open_link(make_context(), view_link(judged, FIRST))
    open_activity(page)
    expect(record_links(unread_part(page))).to_have_count(UNREAD)
    assert LEFT not in names_on_screen(unread_part(page))

    unread_part(page).get_by_role("button", name=f"Mark {UNREAD} read").click()

    expect(unread_part(page)).to_have_count(0)
    assert _unread(judged) == (0, [])
    # Both cases stay in the list.
    assert {DECIDED, LEFT} <= names_on_screen(everything(page)).keys()


def _unread(hub: FixtureHub) -> tuple[int, list[int]]:
    """How many answers, and which decided cases, ``amoeba decisions`` lists."""
    done = hub.clients[SECOND].run("decisions", "-j")
    assert done.code == 0, done.err
    listed: Any = done.json
    return len(listed["records"]), [case["case"] for case in listed["cases"]]


def test_the_kind_menu_lists_the_cases_alone(
    judged: FixtureHub, make_context: ContextMaker
) -> None:
    page = open_link(make_context(), view_link(judged, FIRST))
    open_activity(page)

    page.get_by_role("combobox", name="Kind").select_option(label="Case")

    lines = record_links(everything(page))
    expect(lines).to_have_count(2)
    assert names_on_screen(everything(page)) == {DECIDED: 1, LEFT: 1}
    left = everything(page).get_by_role("listitem").filter(has_text=REASON)
    expect(left).to_contain_text("for you")
