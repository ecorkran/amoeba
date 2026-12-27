"""What Amoeba knows, on the page of a joined machine, in real browsers (slice 385).
Both machines report the rules files they read with the real command."""

from __future__ import annotations

import json
from collections.abc import Generator
from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pytest
from hub_fixture import FIRST, SECOND, FixtureHub, two_machine_hub
from playwright.sync_api import Browser, Locator, Page, expect

from browser.conftest import ContextMaker
from browser.known_support import (
    ENGINE,
    IMPORTED_FILE,
    ONE,
    RULES_FILE,
    SHARED,
    STANDING,
    TOOLS,
    TWO,
    UNREADABLE,
    SharedCheckouts,
    leave_behind,
    register_two_programs,
    report_rules,
)
from browser.page_driving import (
    NEXT_READ_MS,
    expect_signed_in,
    fits_the_screen,
    open_link,
)
from browser.page_support import view_link

PHONE_WIDTH: Final = 390
PHONE: Final = {"width": PHONE_WIDTH, "height": 844}
LINK: Final = "What Amoeba knows"
SHORT_COMMIT_CHARS: Final = 7


@dataclass(frozen=True)
class KnownHub:
    hub: FixtureHub
    shared: SharedCheckouts


@pytest.fixture
def known(tmp_path: Path) -> Generator[KnownHub]:
    """Both programs registered, the rules of both machines stored, ``beta`` behind."""
    with two_machine_hub(tmp_path) as hub:
        shared = register_two_programs(hub)
        report_rules(hub)
        leave_behind(hub, SECOND)
        yield KnownHub(hub, shared)


def open_known(page: Page) -> Page:
    expect_signed_in(page)
    page.get_by_role("link", name=LINK).click()
    expect(page.get_by_role("heading", name="Programs", exact=True)).to_be_visible()
    return page


def member(page: Page, program: str, name: str) -> Locator:
    shown = page.get_by_role("region", name=program, exact=True)
    return shown.get_by_role("region", name=name, exact=True)


def checkout(block: Locator, path: Path) -> Locator:
    # A checkout's own rows of files are list items inside it.
    return block.get_by_role("listitem").filter(has_text=str(path))


def test_two_programs_that_share_a_member_on_two_machines(
    known: KnownHub, make_context: ContextMaker
) -> None:
    page = open_known(open_link(make_context(), view_link(known.hub, FIRST)))

    for program, dependency, not_here in (
        (ONE, f"{ENGINE} (from_source)", TOOLS),
        (TWO, f"{TOOLS} (from_release)", ENGINE),
    ):
        shared = member(page, program, SHARED)
        expect(shared).to_contain_text(f"depends on {dependency}")
        expect(shared).not_to_contain_text(not_here)
        for machine, files in ((FIRST, "2 rules files"), (SECOND, "1 rules file")):
            row = checkout(shared, known.shared.paths[machine])
            commit = known.shared.commits[machine][:SHORT_COMMIT_CHARS]
            expect(row).to_contain_text(machine)
            expect(row).to_contain_text(f"main at {commit}, as reported")
            expect(row.get_by_text(files, exact=True)).to_be_visible()

    # The files are folded; opened, they are in the order they are read.
    row = checkout(member(page, ONE, SHARED), known.shared.paths[FIRST])
    expect(row.get_by_text(IMPORTED_FILE)).to_be_hidden()
    row.get_by_text("2 rules files").click()
    expect(row.get_by_role("listitem")).to_contain_text([RULES_FILE, IMPORTED_FILE])
    expect(row.get_by_text(IMPORTED_FILE)).to_be_visible()


def test_what_is_wrong_is_marked_with_its_word(
    known: KnownHub, make_context: ContextMaker
) -> None:
    page = open_known(open_link(make_context(), view_link(known.hub, FIRST)))

    no_checkout = member(page, TWO, TOOLS)
    expect(no_checkout.get_by_text("No checkout on any machine")).to_be_visible()

    unreadable = member(page, ONE, ENGINE)
    expect(unreadable.get_by_text("Cannot be read")).to_be_visible()
    expect(unreadable.get_by_text(UNREADABLE)).to_be_visible()

    shared = member(page, ONE, SHARED)
    for machine, marks in ((FIRST, 0), (SECOND, 1)):
        row = checkout(shared, known.shared.paths[machine])
        expect(row.get_by_text("behind", exact=True)).to_have_count(marks)


def test_a_standing_answer_shows_and_leaves_at_the_next_read(
    known: KnownHub, make_context: ContextMaker
) -> None:
    page = open_known(open_link(make_context(), view_link(known.hub, FIRST)))
    answers = page.get_by_role("region", name="Standing answers")
    expect(answers).to_contain_text("No standing answers.")

    given = known.hub.clients[FIRST].run("standing", "--text", STANDING, "-j")
    assert given.code == 0, given.err
    expect(answers).to_contain_text(STANDING, timeout=NEXT_READ_MS)

    number = str(json.loads(given.out)["standing_id"])
    done = known.hub.clients[FIRST].run("withdraw", number, "--reason", "a test")
    assert done.code == 0, done.err
    expect(answers).to_contain_text("No standing answers.", timeout=NEXT_READ_MS)


@pytest.mark.parametrize("engine", ["chromium", "webkit"])
def test_nothing_scrolls_sideways_at_a_phones_width(
    engine: str,
    known: KnownHub,
    make_context: ContextMaker,
    request: pytest.FixtureRequest,
) -> None:
    """With every checkout's files open, and a word that has nowhere to break."""
    given = known.hub.clients[FIRST].run("standing", "--text", "unbroken" * 24)
    assert given.code == 0, given.err
    browser: Browser = request.getfixturevalue(engine)
    context = make_context(browser, viewport=PHONE)
    page = open_known(open_link(context, view_link(known.hub, FIRST)))
    folded = page.locator("details > summary")
    expect(folded).to_have_count(4)  # one a checkout of ``shared``, in each program
    for place in range(4):
        folded.nth(place).click()
    expect(page.get_by_text(IMPORTED_FILE).first).to_be_visible()

    assert page.evaluate("window.innerWidth") == PHONE_WIDTH
    assert fits_the_screen(page)
