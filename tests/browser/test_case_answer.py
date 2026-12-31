"""A question an agent handed to the user, answered and dismissed on the page in real
browsers (slice 324).

``session_client.py`` stands in for the agent: its hooks open the case, with a fixture
``claude`` as the judge, and a real ``amoeba-mcp`` serves its session."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import Final

import pytest
from hub_fixture import amoeba_script
from playwright.sync_api import Browser, Locator, Page, expect

from amoeba.operations.case_recommendation import TAKEN_OPENING
from browser.agent_support import SoloMachine, agent, asking, solo_machine
from browser.conftest import ContextMaker
from browser.page_driving import (
    NEXT_READ_MS,
    PHONE,
    PHONE_WIDTH,
    expect_signed_in,
    fits_the_screen,
    open_link,
)
from browser.page_support import running_view
from browser.session_client import Mode

QUESTION: Final = "Teal or amber?"
RECOMMENDS: Final = "Use teal: it reads better on a phone."
#: What the page says of a session that is not running, before and after an answer.
BEFORE_ENDED: Final = "This is recorded, but nothing is told"
AFTER_ENDED: Final = "Nothing was told: the session that asked is not running."
#: The session's first tick, both its hooks, and the page's next read.
CASE_SHOWS_MS: Final = 60_000


@pytest.fixture
def solo(tmp_path: Path) -> SoloMachine:
    return solo_machine(tmp_path / "solo")


@pytest.fixture
def agents() -> Generator[ExitStack]:
    """Every agent a test starts, ended with it."""
    with ExitStack() as started:
        yield started


@contextmanager
def needs_you(
    solo: SoloMachine, make_context: ContextMaker, browser: Browser | None = None
) -> Generator[Page]:
    """The list on a phone-sized page, signed in."""
    with running_view(amoeba_script(), solo.environment) as (_, link):
        page = open_link(make_context(browser, viewport=PHONE), link)
        expect_signed_in(page)
        page.get_by_role("link", name="Needs you").click()
        yield page


def entry(page: Page, question: str = QUESTION) -> Locator:
    """The case under "You decide", once a read has it."""
    decide = page.get_by_role("region", name="You decide", exact=True)
    listed = decide.get_by_role("listitem").filter(has_text=question).first
    expect(listed).to_contain_text("that session waits", timeout=CASE_SHOWS_MS)
    return listed


def expect_nothing_left(page: Page) -> None:
    """Neither the case nor its session, which still runs, is in the next read."""
    expect(page.get_by_text("Nothing needs you.")).to_be_visible(timeout=NEXT_READ_MS)
    expect(page.get_by_text("Waiting, with nothing asked")).to_have_count(0)


def test_the_recommendation_is_taken_and_reaches_the_session(
    solo: SoloMachine, agents: ExitStack, make_context: ContextMaker
) -> None:
    asks = asking(QUESTION, RECOMMENDS)
    one = agents.enter_context(
        agent(solo.environment, solo.checkout, "one", Mode.READ, *asks)
    )
    with needs_you(solo, make_context) as page:
        asked = entry(page)
        expect(asked).to_contain_text(f"Amoeba recommends: {RECOMMENDS}")

        asked.get_by_role("button", name="Do this", exact=True).click()

        form = page.get_by_role("group", name="Answer case 1")
        expect(form).to_contain_text("Recorded as said 2.")
        one.wait_until_got("user:2", f"{TAKEN_OPENING}{RECOMMENDS}")
        expect_nothing_left(page)
        form.get_by_role("button", name="Close").click()
        expect(form).to_have_count(0)


def test_a_typed_answer_reaches_the_session(
    solo: SoloMachine, agents: ExitStack, make_context: ContextMaker
) -> None:
    text = "Amber; see the <guide>."
    asks = asking(QUESTION, RECOMMENDS)
    one = agents.enter_context(
        agent(solo.environment, solo.checkout, "one", Mode.ANSWER, *asks)
    )
    with needs_you(solo, make_context) as page:
        asked = entry(page)
        asked.get_by_label("Your answer").fill(text)

        asked.get_by_role("button", name="Send answer").click()

        form = page.get_by_role("group", name="Answer case 1")
        form.get_by_role("link", name="said 2").click()
        # The record holds the words, and the question they answer.
        expect(page.get_by_text(text).first).to_be_visible()
        expect(page.get_by_text(QUESTION).first).to_be_visible()
        one.wait_until_got("user:2", text)
        page.go_back()
        expect_nothing_left(page)


def test_a_dismissed_question_is_gone_and_nobody_is_told(
    solo: SoloMachine, agents: ExitStack, make_context: ContextMaker
) -> None:
    asks = asking(QUESTION, RECOMMENDS)
    one = agents.enter_context(
        agent(solo.environment, solo.checkout, "one", Mode.READ, *asks)
    )
    with needs_you(solo, make_context) as page:
        asked = entry(page)
        asked.get_by_role("button", name="Dismiss…").click()

        asked.get_by_role("button", name="Dismiss the question").click()

        form = page.get_by_role("group", name="Answer case 1")
        expect(form).to_contain_text("Dismissed. Nobody was told.")
        expect_nothing_left(page)
        # The page's reads took longer than the session's time between two inboxes.
        assert not [line for line in one.lines if line.startswith("one ")]


def test_an_answer_to_a_session_that_ended_is_kept_and_nothing_is_told(
    solo: SoloMachine, agents: ExitStack, make_context: ContextMaker
) -> None:
    asks = asking(QUESTION, RECOMMENDS)
    one = agents.enter_context(
        agent(solo.environment, solo.checkout, "one", Mode.READ, *asks)
    )
    with needs_you(solo, make_context) as page:
        asked = entry(page)

        one.stop()

        # Said before the user types.
        expect(asked).to_contain_text(BEFORE_ENDED, timeout=NEXT_READ_MS)
        asked.get_by_role("button", name="Do this", exact=True).click()
        form = page.get_by_role("group", name="Answer case 1")
        expect(form).to_contain_text(f"Recorded as said 2. {AFTER_ENDED}")
        expect_nothing_left(page)


@pytest.mark.parametrize("engine", ["chromium", "webkit"])
def test_the_list_does_not_scroll_sideways_at_a_phones_width(
    engine: str,
    solo: SoloMachine,
    agents: ExitStack,
    make_context: ContextMaker,
    request: pytest.FixtureRequest,
) -> None:
    """With a question, a recommendation, an answer and a reason that have nowhere to
    break."""
    unbroken = "unbroken" * 24
    asks = asking(f"{unbroken}?", unbroken)
    agents.enter_context(
        agent(solo.environment, solo.checkout, "one", Mode.READ, *asks)
    )
    browser: Browser = request.getfixturevalue(engine)
    with needs_you(solo, make_context, browser) as page:
        asked = entry(page, unbroken)
        asked.get_by_label("Your answer").fill(unbroken)
        asked.get_by_role("button", name="Dismiss…").click()
        asked.get_by_label("Why it is closed").fill(unbroken)
        asked.get_by_text("From a terminal").click()

        assert page.evaluate("window.innerWidth") == PHONE_WIDTH
        assert fits_the_screen(page)
        asked.get_by_role("button", name="Do this", exact=True).click()
        expect(page.get_by_text("Recorded as")).to_be_visible()
        assert fits_the_screen(page)
