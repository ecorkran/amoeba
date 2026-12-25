"""The board and a session's page on a joined machine, in real browsers (slice 382).

The board holds a session in each state on two machines; two of them run in one
checkout, and each of those has said and been told different things.
"""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
from typing import Final

import pytest
from hub_fixture import FIRST, SECOND, FixtureHub, two_machine_hub
from playwright.sync_api import Browser, Locator, Page, expect
from store.decision_support import TOOLS, TRADING

from amoeba.store.vocabulary import SessionState
from browser.board_support import (
    ALL_SESSIONS,
    IDLE,
    IDLE_LINE,
    NO_REPORT,
    SILENT,
    SILENT_LINE,
    WAITING,
    WAITING_LINE,
    WAITING_WORD,
    WORKING,
    WORKING_LINE,
    WORKING_WORD,
    BoardSession,
    report,
    say,
    seed_board,
)
from browser.conftest import ContextMaker
from browser.page_driving import (
    NEXT_READ_MS,
    expect_signed_in,
    fits_the_screen,
    open_link,
)
from browser.page_support import view_link

#: What each session's card must show.
SHOWN_ON_CARD: Final = (
    (WAITING, "waiting on you", WAITING_LINE),
    (WORKING, "working", WORKING_LINE),
    (SILENT, "silent since", SILENT_LINE),
    (IDLE, "idle", IDLE_LINE),
    (NO_REPORT, "no report", None),
)
#: The whole board by program: programs and machines by name, then the board's order.
BY_PROGRAM: Final = (NO_REPORT, SILENT, IDLE, WAITING, WORKING)
PHONE_WIDTH: Final = 390
PHONE: Final = {"width": PHONE_WIDTH, "height": 844}


@pytest.fixture
def board_hub(tmp_path: Path) -> Generator[FixtureHub]:
    with two_machine_hub(tmp_path) as hub:
        seed_board(hub)
        yield hub


def signed_in_page(
    hub: FixtureHub, make_context: ContextMaker, machine: str = FIRST
) -> Page:
    page = open_link(make_context(), view_link(hub, machine))
    expect_signed_in(page)
    return page


def region(within: Page | Locator, name: str) -> Locator:
    return within.get_by_role("region", name=name, exact=True)


def cards(within: Page | Locator) -> Locator:
    return within.locator('a[href^="#/session/"]')


def expect_cards(within: Page | Locator, *sessions: BoardSession) -> None:
    """Exactly these sessions' cards, in this order."""
    found = cards(within)
    expect(found).to_have_count(len(sessions))
    for place, session in enumerate(sessions):
        expect(found.nth(place)).to_have_attribute("href", session.href)


def card_of(page: Page, session: BoardSession) -> Locator:
    return page.locator(f'a[href="{session.href}"]')


def expect_what_each_card_shows(page: Page) -> None:
    for session, state, line in SHOWN_ON_CARD:
        card = card_of(page, session)
        expect(card).to_contain_text(state)
        expect(card).to_contain_text(session.member_name)
        if line is not None:
            expect(card).to_contain_text(line)


def expect_by_state(page: Page) -> None:
    expect(page.get_by_role("link", name="By state")).to_have_attribute(
        "aria-current", "page"
    )
    expect(region(page, "Waiting on you: 1")).to_be_visible()


def expect_session_page(page: Page, session: BoardSession) -> None:
    expect(
        page.get_by_role("heading", level=2, name=session.member_name, exact=True)
    ).to_be_visible()
    expect(region(page, "This session")).to_be_visible()
    assert page.url.endswith(session.href)


def test_each_state_is_on_its_card_in_its_place_in_both_arrangements(
    board_hub: FixtureHub, make_context: ContextMaker
) -> None:
    page = signed_in_page(board_hub, make_context)

    trading, tools = region(page, TRADING), region(page, TOOLS)
    expect_cards(region(trading, FIRST), WAITING, WORKING)
    expect_cards(region(tools, FIRST), NO_REPORT)
    expect_cards(region(tools, SECOND), SILENT, IDLE)
    expect_cards(page, *BY_PROGRAM)
    expect_what_each_card_shows(page)

    page.get_by_role("link", name="By state").click()

    expect_cards(region(page, "Waiting on you: 1"), WAITING)
    expect_cards(region(page, "Working: 1"), WORKING)
    expect_cards(region(page, "Silent: 1"), SILENT)
    expect_cards(region(page, "Idle: 1"), IDLE)
    expect_cards(region(page, "No report: 1"), NO_REPORT)
    expect_cards(page, *ALL_SESSIONS)
    expect_what_each_card_shows(page)


def test_a_session_that_starts_waiting_comes_first_at_the_next_read(
    board_hub: FixtureHub, make_context: ContextMaker
) -> None:
    question = "Push the notes, or hold them?"
    page = signed_in_page(board_hub, make_context)
    beta = region(region(page, TOOLS), SECOND)
    expect_cards(beta, SILENT, IDLE)

    report(board_hub, IDLE, SessionState.WAITING, question)

    # With no reload: the page's own next read moves it.
    expect(cards(beta).first).to_have_attribute("href", IDLE.href, timeout=NEXT_READ_MS)
    expect_cards(beta, IDLE, SILENT)
    expect(card_of(page, IDLE)).to_contain_text("waiting on you")
    expect(card_of(page, IDLE)).to_contain_text(question)

    # The other one has its answer, so this one is first of the whole board by state.
    report(board_hub, WAITING, SessionState.WORKING, "Merging the parser")
    page.get_by_role("link", name="By state").click()
    expect(cards(page).first).to_have_attribute("href", IDLE.href, timeout=NEXT_READ_MS)
    expect_cards(region(page, "Waiting on you: 1"), IDLE)


def test_two_sessions_in_one_checkout_each_show_only_their_own(
    board_hub: FixtureHub, make_context: ContextMaker
) -> None:
    page = signed_in_page(board_hub, make_context)
    own = {
        WAITING: (WAITING_LINE, WAITING_WORD),
        WORKING: (WORKING_LINE, WORKING_WORD),
    }
    for session, other in ((WAITING, WORKING), (WORKING, WAITING)):
        card_of(page, session).click()
        expect_session_page(page, session)
        reports, words = region(page, "Reports"), region(page, "Your words")
        line, word = own[session]
        expect(reports.get_by_role("listitem")).to_have_count(1)
        expect(reports).to_contain_text(line)
        expect(words.get_by_role("listitem")).to_have_count(1)
        expect(words).to_contain_text(word)
        for not_its_own in own[other]:
            expect(page.get_by_text(not_its_own)).to_have_count(0)
        page.get_by_role("link", name="Board").click()
        expect_cards(region(page, TRADING), WAITING, WORKING)


def test_the_way_back_and_a_reload_keep_the_arrangement_and_the_session(
    board_hub: FixtureHub, make_context: ContextMaker
) -> None:
    page = signed_in_page(board_hub, make_context, SECOND)
    page.get_by_role("link", name="By state").click()
    expect_by_state(page)

    card_of(page, WORKING).click()
    expect_session_page(page, WORKING)
    page.get_by_role("link", name="Board").click()
    expect_by_state(page)

    card_of(page, SILENT).click()
    expect_session_page(page, SILENT)
    page.go_back()
    expect_by_state(page)

    page.reload()
    expect_by_state(page)
    card_of(page, SILENT).click()
    expect_session_page(page, SILENT)
    page.reload()
    expect_session_page(page, SILENT)


def test_a_sessions_address_with_no_sign_in_says_how_and_is_kept(
    board_hub: FixtureHub, make_context: ContextMaker
) -> None:
    base, _, _ = view_link(board_hub, FIRST).partition("#")
    page = open_link(make_context(), base + WAITING.href)

    expect(page.get_by_role("alert")).to_contain_text("amoeba view")
    expect(page.get_by_text(WAITING_LINE)).to_have_count(0)
    assert page.url.endswith(WAITING.href)


def test_an_unknown_address_shows_the_board(
    board_hub: FixtureHub, make_context: ContextMaker
) -> None:
    page = signed_in_page(board_hub, make_context)
    card_of(page, WAITING).click()
    expect_session_page(page, WAITING)

    page.evaluate("window.location.hash = '#/nothing/here'")

    expect_cards(page, *BY_PROGRAM)


@pytest.mark.parametrize("engine", ["chromium", "webkit"])
def test_nothing_scrolls_sideways_at_a_phones_width(
    engine: str,
    board_hub: FixtureHub,
    make_context: ContextMaker,
    request: pytest.FixtureRequest,
) -> None:
    """With a line and a word that have nowhere to break, the hardest to fit."""
    unbroken = "unbroken" * 24
    report(board_hub, WAITING, SessionState.WAITING, unbroken)
    say(board_hub, WAITING, unbroken * 4)
    browser: Browser = request.getfixturevalue(engine)
    context = make_context(browser, viewport=PHONE)
    page = open_link(context, view_link(board_hub, FIRST))
    expect_signed_in(page)

    expect(card_of(page, WAITING)).to_contain_text(unbroken)
    assert page.evaluate("window.innerWidth") == PHONE_WIDTH
    assert fits_the_screen(page), "the board by program"
    page.get_by_role("link", name="By state").click()
    expect_by_state(page)
    assert fits_the_screen(page), "the board by state"

    card_of(page, WAITING).click()
    expect_session_page(page, WAITING)
    assert fits_the_screen(page), "a session's page"
    page.locator("summary").first.click()
    expect(page.get_by_text("You said:")).to_be_visible()
    assert fits_the_screen(page), "a session's page with a word open"
