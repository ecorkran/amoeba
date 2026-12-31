"""What the browser tests do with a page: open a link, and check what every page must be
(slices 380 and 382)."""

from __future__ import annotations

from typing import Final

from playwright.sync_api import BrowserContext, Page, expect

PHONE_WIDTH: Final = 390
PHONE: Final = {"width": PHONE_WIDTH, "height": 844}
#: The page's polling period (page/src/data/constants.ts).
POLL_SECONDS: Final = 5
#: Long enough for the page's next read to have been made and drawn, in milliseconds.
NEXT_READ_MS: Final = (POLL_SECONDS + 5) * 1000


def open_link(context: BrowserContext, link: str) -> Page:
    page = context.new_page()
    page.goto(link)
    return page


def expect_signed_in(page: Page) -> None:
    expect(page.get_by_text("live", exact=True)).to_be_visible()
    expect(page.get_by_role("heading", name="Sessions")).to_be_visible()


def fits_the_screen(page: Page) -> bool:
    """Whether the page needs no sideways scrolling."""
    return bool(
        page.evaluate(
            "document.documentElement.scrollWidth"
            " <= document.documentElement.clientWidth"
        )
    )
