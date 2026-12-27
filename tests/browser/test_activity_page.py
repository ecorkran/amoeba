"""What happened across both machines, read, narrowed and marked on the page of a joined
machine, in real browsers (slice 384). The page is ``alpha``'s."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Generator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Final
from urllib.parse import unquote

import pytest
from hub_fixture import FIRST, SECOND, FixtureHub, two_machine_hub
from playwright.sync_api import Browser, Locator, Page, expect
from store.activity_recent import seed_recent
from store.activity_rows import note, report_session
from store.decision_support import CORE, LINT, NAMES

from amoeba.store.store import Store
from browser.conftest import ContextMaker
from browser.page_driving import (
    NEXT_READ_MS,
    expect_signed_in,
    fits_the_screen,
    open_link,
)
from browser.page_support import second_machine_checkout, view_link

PHONE_WIDTH: Final = 390
PHONE: Final = {"width": PHONE_WIDTH, "height": 844}
#: With the other lines ``seed_recent`` writes, three pages of the list.
SEEDED_NOTES: Final = 120
PAGES: Final = 3
#: The answers ``seed_recent`` records: Amoeba's, then the PM's.
UNREAD: Final = 2
BETA_SESSION: Final = "6" * 32
#: The start of a name and a subject that have nowhere to break.
WIDE_NOTE: Final = "wide-note"
RECORD_LINK: Final = re.compile(r"#/activity/[^?/]+$")


@pytest.fixture
def busy(tmp_path: Path) -> Generator[FixtureHub]:
    """Pages of lines on alpha, one session's report on beta, and the hub serving."""
    with two_machine_hub(tmp_path) as hub:
        hub.stop()
        hub.seed(_seed_alpha, FIRST)
        hub.seed(_seed_beta, SECOND)
        hub.start()
        yield hub


def _seed_alpha(store: Store) -> None:
    seed_recent(store, notes=SEEDED_NOTES)
    with store.write() as transaction:
        name = f"{WIDE_NOTE}-{'unbroken' * 12}"
        moment = datetime.now(UTC) - timedelta(minutes=5)
        note(transaction, name, CORE, moment, member=LINT, delivered=[LINT])


def _seed_beta(store: Store) -> None:
    second_machine_checkout(store)
    with store.write() as transaction:
        moment = datetime.now(UTC) - timedelta(minutes=4)
        report_session(transaction, BETA_SESSION, LINT, moment)


def open_activity(page: Page) -> None:
    expect_signed_in(page)
    page.get_by_role("link", name="Activity").click()
    expect(everything(page).get_by_role("listitem").first).to_be_visible()


def everything(page: Page) -> Locator:
    return page.get_by_role("region", name="Everything", exact=True)


def unread_part(page: Page) -> Locator:
    return page.get_by_role("region", name="While you were away", exact=True)


def record_links(part: Locator) -> Locator:
    """Each line's link to its record."""
    return part.get_by_role("listitem").locator("a:has(time)")


def names_on_screen(part: Locator) -> Counter[str]:
    """The record each line on screen is of: a request that ended has two lines."""
    hrefs: list[str] = record_links(part).evaluate_all(
        "links => links.map(link => link.getAttribute('href'))"
    )
    return Counter(unquote(href.rpartition("/")[2]) for href in hrefs)


def names_the_command_gives(hub: FixtureHub) -> Counter[str]:
    """The record of every line, as ``amoeba activity`` gives them to the end."""
    names: Counter[str] = Counter()
    before: tuple[str, ...] = ()
    while True:
        done = hub.clients[SECOND].run("activity", "-j", *before)
        assert done.code == 0, done.err
        page: Any = done.json
        names.update(f"{line['kind']}:{line['id']}" for line in page["lines"])
        if page["next"] is None:
            return names
        before = ("--before", page["next"])


def test_every_page_is_read_to_the_end_while_rows_arrive(
    busy: FixtureHub, make_context: ContextMaker
) -> None:
    repo = busy.clients[SECOND].clone("lint", None, LINT)
    at_first = names_the_command_gives(busy)
    page = open_link(make_context(), view_link(busy, FIRST))
    open_activity(page)
    listed = everything(page)
    older = listed.get_by_role("button", name="Show older")
    arrived: list[str] = []

    for _ in range(PAGES - 1):
        shown = record_links(listed).count()
        older.click()
        expect(record_links(listed).nth(shown)).to_be_visible()
        # Through the door, from the other machine, before the next page is read.
        name = f"arrived-{len(arrived)}"
        sent = busy.clients[SECOND].run_in(
            repo,
            *("send", "--note", "--id", name, "--to", NAMES[CORE]),
            *("--subject", name, "--body", "New."),
        )
        assert sent.code == 0, sent.err
        arrived.append(f"note:{name}")

    expect(older).to_have_count(0)
    assert names_on_screen(listed) == at_first

    listed.get_by_role("button", name="Newest").click()

    expect(listed.get_by_text(arrived[-1].removeprefix("note:"))).to_be_visible()
    newest = names_on_screen(listed)
    assert all(newest[name] == 1 for name in arrived)


def test_the_machine_filter_stays_in_the_address_through_a_reload(
    busy: FixtureHub, make_context: ContextMaker
) -> None:
    page = open_link(make_context(), view_link(busy, FIRST))
    open_activity(page)
    menu = page.get_by_role("combobox", name="Machine")
    expect(menu.get_by_role("option", name=SECOND)).to_have_count(1)

    menu.select_option(SECOND)

    only_beta = {f"report:{_report_of_beta(busy)}": 1}
    expect(record_links(everything(page))).to_have_count(1)
    assert names_on_screen(everything(page)) == only_beta
    assert page.url.endswith(f"#/activity?machine={SECOND}")

    page.reload()

    expect(menu).to_have_value(SECOND)
    expect(record_links(everything(page))).to_have_count(1)
    assert names_on_screen(everything(page)) == only_beta


def _report_of_beta(hub: FixtureHub) -> str:
    done = hub.clients[SECOND].run("activity", "-j", "--machine", SECOND)
    assert done.code == 0, done.err
    page: Any = done.json
    (line,) = page["lines"]
    return str(line["id"])


def test_marking_the_answers_read_moves_the_marker_decisions_starts_from(
    busy: FixtureHub, make_context: ContextMaker
) -> None:
    assert len(_unread_decisions(busy)) == UNREAD
    page = open_link(make_context(), view_link(busy, FIRST))
    open_activity(page)
    expect(record_links(unread_part(page))).to_have_count(UNREAD)
    answers = names_on_screen(unread_part(page))

    unread_part(page).get_by_role("button", name=f"Mark {UNREAD} read").click()

    expect(unread_part(page)).to_have_count(0)
    assert _unread_decisions(busy) == []
    # They stay in the list.
    assert answers <= names_on_screen(everything(page))


def _unread_decisions(hub: FixtureHub) -> list[Any]:
    done = hub.clients[SECOND].run("decisions", "-j")
    assert done.code == 0, done.err
    listed: Any = done.json
    return list(listed["records"])


def test_a_line_opens_its_record_and_the_browsers_back_returns(
    busy: FixtureHub, make_context: ContextMaker
) -> None:
    page = open_link(make_context(), view_link(busy, FIRST))
    open_activity(page)
    page.get_by_role("combobox", name="Kind").select_option("request")
    lines = record_links(everything(page))
    expect(lines).to_have_count(2)

    lines.first.click()

    expect(page.get_by_text("body of ask-1")).to_be_visible()
    expect(page.get_by_text("result of ask-1")).to_be_visible()
    assert RECORD_LINK.search(page.url), page.url

    page.go_back()

    expect(page.get_by_role("combobox", name="Kind")).to_have_value("request")
    expect(lines).to_have_count(2)


@pytest.mark.parametrize("engine", ["chromium", "webkit"])
def test_nothing_scrolls_sideways_at_a_phones_width(
    engine: str,
    busy: FixtureHub,
    make_context: ContextMaker,
    request: pytest.FixtureRequest,
) -> None:
    """The list and a record, with a name and a text that have nowhere to break."""
    browser: Browser = request.getfixturevalue(engine)
    page = open_link(make_context(browser, viewport=PHONE), view_link(busy, FIRST))
    open_activity(page)
    expect(unread_part(page)).to_be_visible(timeout=NEXT_READ_MS)
    wide = everything(page).get_by_role("listitem").filter(has_text=WIDE_NOTE)
    expect(wide).to_have_count(1)

    assert page.evaluate("window.innerWidth") == PHONE_WIDTH
    assert fits_the_screen(page)

    wide.locator("a:has(time)").click()

    expect(page.get_by_text("A body.")).to_be_visible()
    assert page.evaluate("window.innerWidth") == PHONE_WIDTH
    assert fits_the_screen(page)
