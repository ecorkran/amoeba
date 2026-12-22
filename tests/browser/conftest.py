"""The browser tier: real Chromium and WebKit against the built page (slice 380, D14).

Run by ``uv run pytest tests/browser``; a bare ``uv run pytest`` ignores it (the
``addopts`` in ``pyproject.toml``). Browsers come from ``uv run playwright install
chromium webkit``. Every browser, context and hub is closed at the end, pass or fail.
"""

from __future__ import annotations

from collections.abc import Callable, Generator
from pathlib import Path

import pytest
from hub_fixture import FixtureHub, two_machine_hub
from playwright.sync_api import Browser, BrowserContext, Playwright, sync_playwright

from amoeba.hub.view_page import BUILD_COMMAND
from browser.page_support import BUILT_PAGE, seed_hub

type ContextMaker = Callable[..., BrowserContext]


@pytest.fixture(scope="session", autouse=True)
def built_page() -> Path:
    """The page the hub serves; the tests fail, naming the command, when it is not
    built."""
    if not BUILT_PAGE.exists():
        pytest.fail(f"the page is not built: run `{BUILD_COMMAND}`", pytrace=False)
    return BUILT_PAGE


@pytest.fixture(scope="session")
def playwright_driver() -> Generator[Playwright]:
    with sync_playwright() as driver:
        yield driver


@pytest.fixture(scope="session")
def chromium(playwright_driver: Playwright) -> Generator[Browser]:
    browser = playwright_driver.chromium.launch()
    yield browser
    browser.close()


@pytest.fixture(scope="session")
def webkit(playwright_driver: Playwright) -> Generator[Browser]:
    browser = playwright_driver.webkit.launch()
    yield browser
    browser.close()


@pytest.fixture
def make_context(chromium: Browser) -> Generator[ContextMaker]:
    """New Chromium contexts that ignore the hub's certificate errors (a person clicks
    past the warning once); each is closed at the end."""
    made: list[BrowserContext] = []

    def new(browser: Browser | None = None, **options: object) -> BrowserContext:
        context = (browser or chromium).new_context(ignore_https_errors=True, **options)  # type: ignore[arg-type]
        context.set_default_timeout(15_000)
        made.append(context)
        return context

    yield new
    for context in made:
        context.close()


@pytest.fixture
def seeded_hub(tmp_path: Path) -> Generator[FixtureHub]:
    """``alpha`` and ``beta`` joined, each with a session ticking."""
    with two_machine_hub(tmp_path) as hub:
        seed_hub(hub)
        yield hub
