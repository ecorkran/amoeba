"""The user writes to a session from the page, in real browsers (slice 386).

A real ``amoeba-mcp`` serves each session, and ``session_client.py`` stands in for its
agent."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import ExitStack
from pathlib import Path
from typing import Final

import pytest
from hub_fixture import FIRST, SECOND, amoeba_script, two_machine_hub
from playwright.sync_api import Browser, Locator, Page, expect

from browser.agent_support import Agent, SoloMachine, agent, solo_machine
from browser.conftest import ContextMaker
from browser.needs_you_support import stored
from browser.page_driving import (
    NEXT_READ_MS,
    expect_signed_in,
    fits_the_screen,
    open_link,
)
from browser.page_support import running_view, view_link
from browser.session_client import ANSWER, Mode

PHONE_WIDTH: Final = 390
PHONE: Final = {"width": PHONE_WIDTH, "height": 844}
#: A session's first tick, its report, and the page's next read of it.
SESSION_SHOWS_MS: Final = 60_000
#: The session's next ``inbox`` and answer, and the page's next read.
ANSWER_SHOWS_MS: Final = 30_000
NO_MESSAGES: Final = "You have written nothing to this session."


@pytest.fixture
def solo(tmp_path: Path) -> SoloMachine:
    return solo_machine(tmp_path / "solo")


@pytest.fixture
def agents() -> Generator[ExitStack]:
    """Every agent a test starts, ended with it."""
    with ExitStack() as started:
        yield started


def open_session(page: Page, of: Agent) -> None:
    """From the board, the page of ``of``'s session."""
    page.get_by_role("link", name=of.asks).click(timeout=SESSION_SHOWS_MS)
    expect(page.get_by_role("region", name="Write to it")).to_be_visible()


def back_to_board(page: Page) -> None:
    page.get_by_role("link", name="‹ Board").click()
    expect(page.get_by_role("heading", name="Sessions")).to_be_visible()


def box(where: Page | Locator) -> Locator:
    return where.get_by_role("textbox", name="Your message")


def write(page: Page, text: str, number: int) -> None:
    """Type ``text`` in the box of the session that is open, and send it."""
    box(page).fill(text)
    page.get_by_role("button", name="Send", exact=True).click()
    expect(page.get_by_text(f"Sent, as said {number}.")).to_be_visible()


def messages(page: Page) -> Locator:
    return page.get_by_role("region", name="Your messages")


def undelivered(page: Page, text: str) -> Locator:
    """The entry of the message under "Needs you", once a read has it."""
    page.get_by_role("link", name="Needs you").click()
    listed = page.get_by_role("region", name="Needs you", exact=True)
    entry = listed.get_by_role("listitem").filter(has_text=text).first
    expect(entry).to_contain_text(
        "This session ended before it answered.", timeout=NEXT_READ_MS
    )
    return entry


def test_a_message_reaches_one_of_two_sessions_in_a_checkout_and_its_answer_shows(
    solo: SoloMachine, agents: ExitStack, make_context: ContextMaker
) -> None:
    here = (solo.environment, solo.checkout)
    one = agents.enter_context(agent(*here, "one", Mode.ANSWER))
    two = agents.enter_context(agent(*here, "two", Mode.ANSWER))
    with running_view(amoeba_script(), solo.environment) as (_, link):
        page = open_link(make_context(), link)
        open_session(page, one)
        expect(page.get_by_text("Answering:").locator("..")).to_contain_text(one.asks)

        write(page, "Friday", 1)

        one.wait_until_got("user:1", "Friday")
        expect(messages(page)).to_contain_text(ANSWER, timeout=ANSWER_SHOWS_MS)
        expect(messages(page)).to_contain_text("answered")
        back_to_board(page)
        open_session(page, two)
        expect(messages(page)).to_contain_text(NO_MESSAGES)
        # It has read its inbox since, and had nothing to print.
        two_got = "to the other one"
        write(page, two_got, 2)
        two.wait_until_got("user:2", two_got)
    assert one.lines == ["one got user:1 Friday"]
    assert two.lines == [f"two got user:2 {two_got}"]


def test_a_session_that_ends_first_and_its_message_sent_again_to_the_other(
    solo: SoloMachine, agents: ExitStack, make_context: ContextMaker
) -> None:
    text = "Use the second name"
    here = (solo.environment, solo.checkout)
    one = agents.enter_context(agent(*here, "one", Mode.ANSWER))
    two = agents.enter_context(agent(*here, "two", Mode.READ))
    with running_view(amoeba_script(), solo.environment) as (_, link):
        page = open_link(make_context(), link)
        open_session(page, two)
        write(page, text, 1)
        two.wait_until_got("user:1", text)

        two.stop()

        entry = undelivered(page, text)
        entry.get_by_role("button", name="Send it again…").click()
        expect(box(entry)).to_have_value(text)
        # Only the other one is offered: the session that ended is not.
        entry.get_by_role("radio").check()
        entry.get_by_role("button", name="Send", exact=True).click()
        listed = page.get_by_role("region", name="Needs you", exact=True)
        expect(listed).to_contain_text("Sent, as said 2.")
        listed.get_by_role("button", name="Close").click()
        one.wait_until_got("user:2", text)
        # What is left is the other session, which waits with a line of its own.
        expect(listed.get_by_text("your message was not answered")).to_have_count(
            0, timeout=NEXT_READ_MS
        )
        back_to_board(page)
        open_session(page, one)
        expect(messages(page)).to_contain_text(ANSWER, timeout=ANSWER_SHOWS_MS)
        # It was asked by the session that ended, and that question came with it.
        expect(messages(page)).to_contain_text(two.asks)
    assert one.lines == [f"one got user:2 {text}"]


def test_a_message_to_a_session_on_a_machine_that_is_removed_is_dropped(
    tmp_path: Path, agents: ExitStack, make_context: ContextMaker
) -> None:
    text = "Hold it until Friday."
    with two_machine_hub(tmp_path) as hub:
        beta = hub.clients[SECOND]
        repo = beta.clone("shared", None, "beta-project")
        added = beta.run_in(repo, "add", "--program", "pair")
        assert added.code == 0, added.err
        away = agent(hub.env_for(beta.home), repo, "away", Mode.READ)
        reading = agents.enter_context(away)
        page = open_link(make_context(), view_link(hub, FIRST))
        expect_signed_in(page)
        open_session(page, reading)
        write(page, text, 1)
        reading.wait_until_got("user:1", text)

        removed = hub.run_in(hub.home, "hub", "rm", SECOND)

        assert removed.code == 0, removed.err
        entry = undelivered(page, text)
        expect(entry).to_contain_text(f"on {SECOND}")
        entry.get_by_role("button", name="Send it again…").click()
        expect(entry).to_contain_text("has no running session that this can be sent to")
        expect(entry.get_by_role("textbox")).to_have_count(0)
        entry.get_by_role("button", name="Drop it").click()
        expect(page.get_by_text("Nothing needs you.")).to_be_visible(
            timeout=NEXT_READ_MS
        )
        states = "SELECT state, reason FROM messages WHERE kind = 'user'"
        assert stored(hub, states) == [("cancelled", None)]


@pytest.mark.parametrize("engine", ["chromium", "webkit"])
def test_nothing_scrolls_sideways_at_a_phones_width(
    engine: str,
    solo: SoloMachine,
    agents: ExitStack,
    make_context: ContextMaker,
    request: pytest.FixtureRequest,
) -> None:
    """The session's page with a message on it, and the entry with its form open, with
    text that has nowhere to break."""
    unbroken = "unbroken" * 24
    here = (solo.environment, solo.checkout)
    agents.enter_context(agent(*here, "one", Mode.READ))
    two = agents.enter_context(agent(*here, "two", Mode.READ))
    browser: Browser = request.getfixturevalue(engine)
    with running_view(amoeba_script(), solo.environment) as (_, link):
        page = open_link(make_context(browser, viewport=PHONE), link)
        open_session(page, two)
        write(page, unbroken, 1)
        expect(messages(page)).to_contain_text(unbroken, timeout=NEXT_READ_MS)
        box(page).fill(unbroken)
        assert page.evaluate("window.innerWidth") == PHONE_WIDTH
        assert fits_the_screen(page)
        two.wait_until_got("user:1", unbroken)

        two.stop()

        entry = undelivered(page, unbroken)
        entry.get_by_role("button", name="Send it again…").click()
        expect(entry.get_by_role("radio")).to_be_visible()
        assert fits_the_screen(page)
