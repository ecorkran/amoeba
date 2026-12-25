"""The page on a joined machine, in real browsers (slice 380, D2, D3, D10, D14).

Each test starts a hub with ``alpha`` and ``beta`` joined and a session ticking from
each, signs a browser in with the link ``amoeba view`` prints, and checks what the page
shows. Every one that signs in also checks that no code or cookie value was kept.
"""

from __future__ import annotations

from typing import Any, cast

from hub_fixture import FIRST, SECOND, FixtureHub
from playwright.sync_api import BrowserContext, Page, Playwright, Request, expect

from amoeba.store.vocabulary import SessionState
from browser.conftest import ContextMaker
from browser.page_support import (
    MEMBER_NAME_OF,
    PROGRAM_OF,
    assert_no_secret,
    code_of,
    report,
    view_link,
)

#: The page's polling period (page/src/data/constants.ts).
POLL_SECONDS = 5
SIGN_IN_PATH = "/view/sign-in"
READ_PATH = "/view/call/list"
SETTLE_SECONDS = 1.5


def device(driver: Playwright, name: str) -> dict[str, Any]:
    """Playwright's profile of a phone or a tablet."""
    # Playwright types ``devices`` as a bare ``Dict``.
    profiles = cast("dict[str, dict[str, Any]]", driver.devices)  # pyright: ignore[reportUnknownMemberType]
    return profiles[name]


def wait(page: Page, seconds: float) -> None:
    """Wait while the page's events are delivered (``time.sleep`` would hold them)."""
    page.wait_for_timeout(int(seconds * 1000))


def open_link(context: BrowserContext, link: str) -> Page:
    page = context.new_page()
    page.goto(link)
    return page


def expect_signed_in(page: Page) -> None:
    expect(page.get_by_text("live", exact=True)).to_be_visible()
    expect(page.get_by_role("heading", name="Sessions")).to_be_visible()


def cookie_value(context: BrowserContext) -> str:
    values = [
        cookie.get("value", "")
        for cookie in context.cookies()
        if cookie.get("name", "").startswith("amoeba_view_")
    ]
    assert len(values) == 1, values
    return values[0]


def expect_both_lists(page: Page) -> None:
    """Both machines, and each machine's session under its program and machine."""
    machines = page.get_by_role("region", name="Machines")
    for machine in (FIRST, SECOND):
        expect(machines.get_by_text(machine, exact=True)).to_be_visible()
    for machine in (FIRST, SECOND):
        program = page.get_by_role("region", name=PROGRAM_OF[machine], exact=True)
        group = program.get_by_role("region", name=machine, exact=True)
        expect(group.get_by_text(MEMBER_NAME_OF[machine])).to_be_visible()
    # Nothing is under the wrong program.
    wrong = page.get_by_role("region", name=PROGRAM_OF[FIRST], exact=True)
    expect(wrong.get_by_text(MEMBER_NAME_OF[SECOND])).to_have_count(0)


def test_the_link_signs_in_and_both_lists_show(
    seeded_hub: FixtureHub, make_context: ContextMaker
) -> None:
    link = view_link(seeded_hub, FIRST)
    context = make_context()
    page = open_link(context, link)

    expect_signed_in(page)
    expect_both_lists(page)
    assert "#code=" not in page.url, "the code stays in the address bar"
    assert_no_secret(seeded_hub, code_of(link), cookie_value(context))


def test_a_session_shows_what_it_last_reported(
    seeded_hub: FixtureHub, make_context: ContextMaker
) -> None:
    line = "Merge <b>now</b>, or hold it?"
    report(seeded_hub, FIRST, SessionState.WORKING, "Reading the plan")
    link = view_link(seeded_hub, FIRST)
    page = open_link(make_context(), link)
    expect_signed_in(page)
    first = page.get_by_role("region", name=PROGRAM_OF[FIRST], exact=True)
    second = page.get_by_role("region", name=PROGRAM_OF[SECOND], exact=True)

    expect(first.get_by_text("working", exact=True)).to_be_visible()
    expect(first.get_by_text("Reading the plan", exact=True)).to_be_visible()
    expect(second.get_by_text("no report", exact=True)).to_be_visible()

    report(seeded_hub, FIRST, SessionState.WAITING, line)

    # The page's next read shows it, with no reload.
    expect(first.get_by_text("waiting on you", exact=True)).to_be_visible(
        timeout=(POLL_SECONDS + 5) * 1000
    )
    expect(first.get_by_text(line, exact=True)).to_be_visible()
    expect(first.get_by_text("Reading the plan")).to_have_count(0)


def test_a_used_link_is_refused_in_a_new_context_and_harmless_in_the_signed_in_one(
    seeded_hub: FixtureHub, make_context: ContextMaker
) -> None:
    link = view_link(seeded_hub, FIRST)
    first = make_context()
    expect_signed_in(open_link(first, link))

    stranger = open_link(make_context(), link)
    alert = stranger.get_by_role("alert")
    expect(alert).to_contain_text("amoeba view")
    expect(alert).to_contain_text("already used")

    again = open_link(first, link)
    expect_signed_in(again)
    expect_both_lists(again)
    assert_no_secret(seeded_hub, code_of(link), cookie_value(first))


def test_a_link_never_loaded_in_one_context_signs_in_another(
    seeded_hub: FixtureHub, make_context: ContextMaker
) -> None:
    link = view_link(seeded_hub, SECOND)
    make_context()  # a context that never loads it
    other = make_context()
    page = open_link(other, link)

    expect_signed_in(page)
    expect_both_lists(page)
    assert_no_secret(seeded_hub, code_of(link), cookie_value(other))


def test_a_lost_sign_in_reply_says_to_run_view_again_and_a_new_link_works(
    seeded_hub: FixtureHub, make_context: ContextMaker
) -> None:
    link = view_link(seeded_hub, FIRST)
    context = make_context()
    context.route(
        f"**{SIGN_IN_PATH}",
        # The request reaches the hub and spends the code; the reply never arrives.
        lambda route: (route.fetch(), route.abort())[1],
    )
    page = open_link(context, link)
    alert = page.get_by_role("alert")
    expect(alert).to_contain_text("did not answer")
    expect(alert).to_contain_text("amoeba view")

    fresh = view_link(seeded_hub, FIRST)
    other = make_context()
    next_page = open_link(other, fresh)
    expect_signed_in(next_page)
    expect_both_lists(next_page)
    assert_no_secret(seeded_hub, code_of(link), code_of(fresh), cookie_value(other))


def test_sign_out_all_from_beta_signs_the_page_out_at_its_next_read(
    seeded_hub: FixtureHub, make_context: ContextMaker
) -> None:
    link = view_link(seeded_hub, FIRST)
    context = make_context()
    page = open_link(context, link)
    expect_signed_in(page)
    cookie = cookie_value(context)

    done = seeded_hub.clients[SECOND].run("view", "--sign-out-all")
    assert done.code == 0, done.err
    assert done.out.strip() == "1"

    expect(page.get_by_text("signed out", exact=True)).to_be_visible(
        timeout=(POLL_SECONDS + 5) * 1000
    )
    expect(page.get_by_role("alert")).to_contain_text("amoeba view")
    assert_no_secret(seeded_hub, code_of(link), cookie)


def test_the_page_shows_a_stopped_hub_and_recovers_with_no_new_sign_in(
    seeded_hub: FixtureHub, make_context: ContextMaker
) -> None:
    link = view_link(seeded_hub, FIRST)
    context = make_context()
    page = context.new_page()
    sign_ins: list[Request] = []
    page.on(
        "request",
        lambda r: sign_ins.append(r) if r.url.endswith(SIGN_IN_PATH) else None,
    )
    page.goto(link)
    expect_signed_in(page)

    seeded_hub.stop()
    expect(page.get_by_text("cannot reach the hub", exact=True)).to_be_visible(
        timeout=(POLL_SECONDS + 10) * 1000
    )
    seeded_hub.start()
    expect(page.get_by_text("live", exact=True)).to_be_visible(
        timeout=(POLL_SECONDS + 10) * 1000
    )
    expect_both_lists(page)
    assert len(sign_ins) == 1, "the restart needed no new sign-in"
    assert_no_secret(seeded_hub, code_of(link), cookie_value(context))


def _set_visibility(page: Page, state: str) -> None:
    page.evaluate(
        """(state) => {
            const set = (name, value) =>
                Object.defineProperty(document, name, {value, configurable: true});
            set('visibilityState', state);
            set('hidden', state === 'hidden');
            document.dispatchEvent(new Event('visibilitychange', {bubbles: true}));
        }""",
        state,
    )


def test_reads_come_every_five_seconds_none_while_hidden_and_one_at_once_when_shown(
    seeded_hub: FixtureHub, make_context: ContextMaker
) -> None:
    link = view_link(seeded_hub, FIRST)
    context = make_context()
    page = context.new_page()
    reads: list[Request] = []
    page.on(
        "request",
        lambda r: reads.append(r) if r.url.endswith(READ_PATH) else None,
    )
    page.goto(link)
    expect_signed_in(page)
    wait(page, SETTLE_SECONDS)

    # Every five seconds: two reads (machines, sessions) a cycle.
    before = len(reads)
    wait(page, 2 * POLL_SECONDS + 1)
    cycles = (len(reads) - before) / 2
    assert cycles == 2, f"{cycles} cycles in {2 * POLL_SECONDS + 1}s"

    _set_visibility(page, "hidden")
    wait(page, SETTLE_SECONDS)
    before = len(reads)
    wait(page, POLL_SECONDS + 2)
    assert len(reads) == before, "no read while the tab is hidden"

    _set_visibility(page, "visible")
    wait(page, SETTLE_SECONDS)
    assert len(reads) == before + 2, "one read of both lists at once"
    assert_no_secret(seeded_hub, code_of(link), cookie_value(context))


def _fits_the_screen(page: Page) -> bool:
    return bool(
        page.evaluate(
            "document.documentElement.scrollWidth"
            " <= document.documentElement.clientWidth"
        )
    )


def test_a_phone_in_chromium_shows_both_lists_without_scrolling_sideways(
    seeded_hub: FixtureHub, make_context: ContextMaker, playwright_driver: Playwright
) -> None:
    link = view_link(seeded_hub, FIRST)
    context = make_context(**device(playwright_driver, "Pixel 7"))
    page = open_link(context, link)

    expect_signed_in(page)
    expect_both_lists(page)
    assert _fits_the_screen(page)
    assert_no_secret(seeded_hub, code_of(link), cookie_value(context))


def test_a_tablet_in_webkit_shows_both_lists_without_scrolling_sideways(
    seeded_hub: FixtureHub, make_context: ContextMaker, playwright_driver: Playwright
) -> None:
    from playwright.sync_api import Browser

    webkit: Browser = playwright_driver.webkit.launch()
    try:
        link = view_link(seeded_hub, FIRST)
        context = make_context(webkit, **device(playwright_driver, "iPad Pro 11"))
        page = open_link(context, link)

        expect_signed_in(page)
        expect_both_lists(page)
        assert _fits_the_screen(page)
        assert_no_secret(seeded_hub, code_of(link), cookie_value(context))
    finally:
        webkit.close()
