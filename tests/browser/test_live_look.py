"""The page's look changes in a running browser with no reload (slice 380, D11).

A copy of ``page/`` (with ``node_modules`` linked) runs ``pnpm dev:fixtures``; a value
in the copy's ``tokens.css`` is changed, and every element that used it changes with
the page's own state kept.
"""

from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import threading
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Final

from hub.start_support import free_port
from playwright.sync_api import Page, expect
from process_containment import contained_popen

from browser.conftest import ContextMaker
from browser.page_support import PAGE_DIRECTORY, STOP_SECONDS

TOKENS: Final = Path("src") / "look" / "tokens.css"
TOKEN: Final = "--accent-text"
NEW_VALUE: Final = "rgb(255, 0, 0)"
SERVING: Final = "Local:"
#: Vite colors its output when ``CI`` is set, even into a pipe: ``Local`` and its
#: colon then have an escape sequence between them, so the line is read without them.
ANSI_ESCAPE: Final = re.compile(r"\x1b\[[0-9;]*m")
#: How long the dev server has to print its serving line before it is ended.
SERVE_SECONDS: Final = 60.0
#: The computed color of ``var(--accent-text)``, from a probe element in the page.
PROBE: Final = """() => {
    const probe = document.createElement('span');
    probe.style.color = 'var(--accent-text)';
    document.body.append(probe);
    const color = getComputedStyle(probe).color;
    probe.remove();
    return color;
}"""
#: Tag every element that shows the accent in a color property; returns how many.
TAG_USERS: Final = """(accent) => {
    let count = 0;
    for (const element of document.querySelectorAll('body *')) {
        const style = getComputedStyle(element);
        const colors = [style.color, style.backgroundColor, style.borderTopColor];
        if (colors.includes(accent)) {
            element.setAttribute('data-uses-accent', '');
            count += 1;
        }
    }
    return count;
}"""
#: Whether every tagged element now shows ``accent`` in one of its color properties.
ALL_CHANGED: Final = """(accent) => {
    const tagged = document.querySelectorAll('[data-uses-accent]');
    return tagged.length > 0 && [...tagged].every((element) => {
        const style = getComputedStyle(element);
        const colors = [style.color, style.backgroundColor, style.borderTopColor];
        return colors.includes(accent);
    });
}"""


def _copy_of_page(root: Path) -> Path:
    copy = root / "page-copy"
    shutil.copytree(
        PAGE_DIRECTORY,
        copy,
        ignore=shutil.ignore_patterns("node_modules", "dist", ".vite"),
    )
    (copy / "node_modules").symlink_to(PAGE_DIRECTORY / "node_modules")
    return copy


@contextmanager
def _dev_server(copy: Path, port: int) -> Generator[str]:
    """``pnpm dev:fixtures`` in ``copy``; yields the page's address. The process and
    the shells and servers under it are one session, ended together."""
    pnpm = shutil.which("pnpm")
    assert pnpm is not None, "pnpm is not on the PATH"
    child = contained_popen(
        [
            pnpm,
            "dev:fixtures",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--strictPort",
        ],
        cwd=copy,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    )
    # Ends a server that never prints its serving line, so the read below returns.
    give_up = threading.Timer(SERVE_SECONDS, os.killpg, (child.pid, signal.SIGKILL))
    give_up.start()
    try:
        assert child.stdout is not None
        seen: list[str] = []
        for line in child.stdout:
            seen.append(line)
            if SERVING in ANSI_ESCAPE.sub("", line):
                break
        else:
            raise AssertionError(f"the dev server never served: {''.join(seen)}")
        give_up.cancel()
        yield f"http://127.0.0.1:{port}/view/?fixture=full"
    finally:
        give_up.cancel()
        if child.poll() is None:
            os.killpg(child.pid, signal.SIGTERM)
        child.wait(timeout=STOP_SECONDS)


def _accent_changed(page: Page) -> None:
    page.wait_for_function(ALL_CHANGED, arg=NEW_VALUE)


def test_a_changed_token_changes_every_element_that_uses_it_with_no_reload(
    tmp_path: Path, make_context: ContextMaker
) -> None:
    copy = _copy_of_page(tmp_path)
    with _dev_server(copy, free_port()) as address:
        page = make_context().new_page()
        page.goto(address)
        expect(page.get_by_text("live", exact=True)).to_be_visible()
        page.evaluate("window.__kept = 'still here'")
        users = page.evaluate(TAG_USERS, page.evaluate(PROBE))
        assert users > 0, "nothing on the page shows the accent text"

        tokens = copy / TOKENS
        text = tokens.read_text(encoding="utf-8")
        light = f"{TOKEN}: oklch(0.45 0.12 174);"
        assert light in text, "the light accent-text moved: update this test"
        tokens.write_text(
            text.replace(light, f"{TOKEN}: {NEW_VALUE};", 1), encoding="utf-8"
        )

        _accent_changed(page)
        assert page.evaluate("window.__kept") == "still here", "the page reloaded"
