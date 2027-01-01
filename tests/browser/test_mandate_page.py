"""The user tells a session from its page to carry on with an initiative, lifts a stop
and ends it, in real browsers (slice 325).

``session_client.py`` stands in for the agent, with a real ``amoeba-mcp``; its later
turns end through the real hook, which reads a plan from a stub ``cf``."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import ExitStack
from pathlib import Path
from typing import Final

import pytest
from hub_fixture import amoeba_script
from playwright.sync_api import Browser, Locator, Page, expect

from browser.agent_support import MEMBER, SoloMachine, agent, solo_machine
from browser.carry_support import HOOKED, INITIATIVE, end_a_turn, give_it_a_plan
from browser.conftest import ContextMaker
from browser.page_driving import (
    NEXT_READ_MS,
    PHONE,
    PHONE_WIDTH,
    fits_the_screen,
    open_link,
)
from browser.page_support import running_view
from browser.session_client import Mode

#: The session's first tick, both its hooks, and the page's next read.
SESSION_SHOWS_MS: Final = 60_000
#: What it says by what is picked below.
SENTENCE: Final = (
    f"Carry on with initiative {INITIATIVE}: each slice end to end, to the last merge. "
    f"Stop before {INITIATIVE}."
)


@pytest.fixture
def solo(tmp_path: Path) -> SoloMachine:
    machine = solo_machine(tmp_path / "solo")
    give_it_a_plan(machine)
    return machine


@pytest.fixture
def agents() -> Generator[ExitStack]:
    """Every agent a test starts, ended with it."""
    with ExitStack() as started:
        yield started


def form_of(page: Page) -> Locator:
    """The form of the one session's page, from the board."""
    page.get_by_role("link", name=MEMBER).first.click(timeout=SESSION_SHOWS_MS)
    form = page.get_by_role("form", name="Carry on with an initiative")
    expect(form).to_be_visible(timeout=SESSION_SHOWS_MS)
    return form


def pick(form: Locator) -> None:
    """The initiative, with a stop before its first slice. Only the order is missing
    before the last press."""
    form.get_by_label("Initiative").fill(str(INITIATIVE))
    form.get_by_label("Stop before slices").fill(str(INITIATIVE))
    expect(form.get_by_role("button", name="Carry on")).to_be_disabled()
    form.get_by_label("each slice end to end").check()
    expect(form).to_contain_text(SENTENCE)


def give(form: Locator) -> None:
    form.get_by_role("button", name="Carry on").click()
    expect(form).to_contain_text("Given as mandate 1, with your words as said 2.")


def carrying(page: Page) -> Locator:
    """The section on the page of "Needs you"."""
    page.get_by_role("link", name="Needs you").click()
    return page.get_by_role("region", name="Carrying on")


def stop_of(page: Page) -> Locator:
    """The entry that says where it was stopped, as the user asked."""
    listed = page.get_by_role("listitem").filter(has_text=str(INITIATIVE))
    return listed.filter(
        has=page.get_by_role("button", name="Do this", exact=True)
    ).first


def test_a_mandate_reaches_its_session_and_a_stop_is_lifted_and_it_is_stopped(
    solo: SoloMachine, agents: ExitStack, make_context: ContextMaker
) -> None:
    here = (solo.environment, solo.checkout)
    one = agents.enter_context(agent(*here, "one", Mode.READ, *HOOKED))
    with running_view(amoeba_script(), solo.environment) as (_, link):
        page = open_link(make_context(), link)
        form = form_of(page)
        pick(form)

        give(form)

        one.wait_until_got("user:2", SENTENCE)
        section = carrying(page)
        expect(section).to_contain_text("no step yet", timeout=NEXT_READ_MS)
        expect(section).to_contain_text(f"“{SENTENCE}” said 2")

        end_a_turn(solo, "one", "I have read it.")

        expect(section).to_contain_text("held", timeout=NEXT_READ_MS)
        asked = stop_of(page)
        asked.get_by_role("button", name="Do this", exact=True).click()
        expect(page.get_by_text("Recorded as said 3.")).to_be_visible()
        expect(section).not_to_contain_text("held", timeout=NEXT_READ_MS)

        told = end_a_turn(solo, "one", "I go on.")

        assert "Start it now in" in told
        given = f"design of {INITIATIVE} given"
        expect(section).to_contain_text(given, timeout=NEXT_READ_MS)
        section.get_by_role("button", name="Stop…").click()
        expect(section).to_contain_text("A run that is under way goes on")
        section.get_by_role("button", name="Stop carrying on").click()
        nothing = "No session is carrying on with an initiative."
        expect(section).to_contain_text(nothing, timeout=NEXT_READ_MS)


@pytest.mark.parametrize("engine", ["chromium", "webkit"])
def test_neither_the_form_nor_the_section_scrolls_sideways_at_a_phones_width(
    engine: str,
    solo: SoloMachine,
    agents: ExitStack,
    make_context: ContextMaker,
    request: pytest.FixtureRequest,
) -> None:
    """The form, with a stop that is no slice and has nowhere to break, and filled in;
    the section, with a mandate that is held and about to be stopped."""
    here = (solo.environment, solo.checkout)
    agents.enter_context(agent(*here, "one", Mode.READ, *HOOKED))
    browser: Browser = request.getfixturevalue(engine)
    with running_view(amoeba_script(), solo.environment) as (_, link):
        page = open_link(make_context(browser, viewport=PHONE), link)
        form = form_of(page)
        assert page.evaluate("window.innerWidth") == PHONE_WIDTH
        form.get_by_label("Stop before slices").fill("unbroken" * 24)
        assert fits_the_screen(page)
        pick(form)
        assert fits_the_screen(page)
        give(form)
        end_a_turn(solo, "one", "I have read it.")

        section = carrying(page)

        expect(section).to_contain_text("held", timeout=NEXT_READ_MS)
        section.get_by_role("button", name="Stop…").click()
        expect(stop_of(page)).to_be_visible()
        assert fits_the_screen(page)
