"""What needs the PM, answered and dismissed on the page of a joined machine, in real
browsers (slice 383). The runs are on ``beta``; the page is ``alpha``'s."""

from __future__ import annotations

from collections.abc import Generator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import pytest
from fake_sq import FakeSq
from hub_fixture import FIRST, SECOND, FixtureHub, two_machine_hub
from playwright.sync_api import Browser, Locator, Page, expect

from browser.conftest import ContextMaker
from browser.needs_you_support import (
    ASKING_RUN,
    BLOCKED_RUN,
    QUESTION,
    QUESTION_KEY,
    call_from,
    report_runs,
    seed_waiting_runs,
    stored,
    wait_for,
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
ANSWER_PATH: Final = "/view/call/answer"
#: What the captured run file's ``BLOCKED:`` line says.
BLOCKED_TEXT: Final = "The note service API key is missing"
QUESTION_STATE: Final = "SELECT state, closed_reason, closed_detail FROM questions"


@dataclass(frozen=True)
class WaitingHub:
    hub: FixtureHub
    beta_sq: FakeSq


@pytest.fixture
def waiting(tmp_path: Path) -> Generator[WaitingHub]:
    with two_machine_hub(tmp_path) as hub:
        yield WaitingHub(hub, seed_waiting_runs(hub))


def open_needs_you(waiting: WaitingHub, make_context: ContextMaker) -> Page:
    page = open_link(make_context(), view_link(waiting.hub, FIRST))
    expect_signed_in(page)
    page.get_by_role("link", name="Needs you").click()
    expect(page.get_by_role("heading", name="Needs you")).to_be_visible()
    return page


def form(page: Page) -> Locator:
    return page.get_by_role("group", name=f"Answer {ASKING_RUN}")


def entry(page: Page, run_id: str) -> Locator:
    listed = page.get_by_role("region", name="Needs you", exact=True)
    return listed.get_by_role("listitem").filter(has_text=run_id).first


def test_an_answer_on_the_page_is_resumed_by_the_machine_that_holds_the_run(
    waiting: WaitingHub, make_context: ContextMaker
) -> None:
    text = "300 lines; it's in the <guide>."
    page = open_needs_you(waiting, make_context)
    expect(entry(page, ASKING_RUN)).to_contain_text(QUESTION)
    expect(entry(page, ASKING_RUN)).to_contain_text(f"on {SECOND}")

    form(page).get_by_label("Your answer").fill(text)
    form(page).get_by_role("button", name="Send answer").click()

    expect(form(page)).to_contain_text("Recorded as answer")
    expect(form(page)).to_contain_text(f"{SECOND} hands it to the run at its next call")
    expect(form(page)).to_contain_text("It last called")
    ((number, via),) = stored(waiting.hub, "SELECT seq, via FROM answers")
    assert via == "page"
    expect(form(page)).to_contain_text(f"amoeba retract {number}")
    assert waiting.beta_sq.run_calls() == []

    call_from(waiting.hub, SECOND)

    wait_for(lambda: bool(waiting.beta_sq.run_calls()), "beta resumes the run")
    (resumed,) = waiting.beta_sq.run_calls()
    assert resumed[:3] == ["run", "--resume", ASKING_RUN]
    assert resumed[-1].endswith(f"Answer: {text}")


def test_a_blocked_run_shows_its_line_and_the_command_that_resumes_it(
    waiting: WaitingHub, make_context: ContextMaker
) -> None:
    page = open_needs_you(waiting, make_context)
    expect(page.get_by_text(BLOCKED_RUN)).to_have_count(0)

    report_runs(waiting.hub)

    # With no reload: the page's own next read lists it.
    blocked = entry(page, BLOCKED_RUN)
    expect(blocked).to_contain_text(BLOCKED_TEXT, timeout=NEXT_READ_MS)
    expect(blocked).to_contain_text(f"Run on {SECOND}:")
    expect(blocked).to_contain_text(f"sq run --resume {BLOCKED_RUN}")
    expect(blocked.get_by_role("group")).to_have_count(0)
    # The run whose question is on record is listed once, as the question.
    expect(page.get_by_text("paused run", exact=True)).to_have_count(1)


@pytest.mark.parametrize("origin", ["https://other.example", None])
def test_a_write_from_another_site_is_refused_and_writes_nothing(
    origin: str | None, waiting: WaitingHub, make_context: ContextMaker
) -> None:
    page = open_needs_you(waiting, make_context)
    expect(form(page)).to_be_visible()
    before = stored(waiting.hub, QUESTION_STATE)
    document = {
        "run_id": QUESTION_KEY.run_id,
        "paused_at": QUESTION_KEY.paused_at,
        "text": "not yours",
    }

    # With this browser's own cookie, which another site's page would be sent with.
    reply = page.request.post(
        f"https://{waiting.hub.address}{ANSWER_PATH}",
        data={"document": document},
        headers={} if origin is None else {"Origin": origin},
    )

    assert reply.status == 403, reply.text()
    refused: dict[str, Any] = reply.json()
    assert refused["outcome"] == "refused"
    assert stored(waiting.hub, "SELECT * FROM answers") == []
    assert stored(waiting.hub, QUESTION_STATE) == before


def test_a_dismissed_question_is_closed_and_its_run_is_not_listed_again(
    waiting: WaitingHub, make_context: ContextMaker
) -> None:
    reason = "The slice was dropped."
    page = open_needs_you(waiting, make_context)

    form(page).get_by_role("button", name="Dismiss…").click()
    send = form(page).get_by_role("button", name="Dismiss the question")
    expect(send).to_be_disabled()
    form(page).get_by_label("Why it is closed without an answer").fill(reason)
    send.click()

    expect(form(page)).to_contain_text("Dismissed.")
    assert stored(waiting.hub, QUESTION_STATE) == [("closed", "dismissed", reason)]
    form(page).get_by_role("button", name="Close").click()

    report_runs(waiting.hub)

    # The report holds both runs; only the other one is listed.
    expect(entry(page, BLOCKED_RUN)).to_be_visible(timeout=NEXT_READ_MS)
    expect(page.get_by_text(ASKING_RUN)).to_have_count(0)


@pytest.mark.parametrize("engine", ["chromium", "webkit"])
def test_nothing_scrolls_sideways_at_a_phones_width(
    engine: str,
    waiting: WaitingHub,
    make_context: ContextMaker,
    request: pytest.FixtureRequest,
) -> None:
    """With every part of an entry open, and text that has nowhere to break."""
    report_runs(waiting.hub)
    browser: Browser = request.getfixturevalue(engine)
    page = open_link(
        make_context(browser, viewport=PHONE), view_link(waiting.hub, FIRST)
    )
    expect_signed_in(page)
    page.get_by_role("link", name="Needs you").click()
    expect(entry(page, BLOCKED_RUN)).to_contain_text(BLOCKED_TEXT)
    form(page).get_by_label("Your answer").fill("unbroken" * 24)
    form(page).get_by_role("button", name="Dismiss…").click()
    page.get_by_text("From a terminal").click()
    expect(page.get_by_text("amoeba answer")).to_be_visible()

    assert page.evaluate("window.innerWidth") == PHONE_WIDTH
    assert fits_the_screen(page)
