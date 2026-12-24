"""Page readers for the door load case (slice 380, 12.1).

A page reader is a browser's traffic without the browser: it signs in with its own
one-time code over HTTPS, then makes the page's two reads every five seconds with its
cookie and its ``Origin``, as ``page/`` does. Reading every second, five times what a
page does, asked for more than a CI runner can serve beside the ticks: the calls queued,
and the slowest one measured the runner's speed, not the hub (0.5.0 and 0.5.3's CI).
"""

from __future__ import annotations

import http.client
import json
import ssl
import time
from collections.abc import Callable
from pathlib import Path
from typing import Final
from urllib.parse import urlsplit

from browser.page_support import code_of, link_in
from hub_fixture import FIRST, FixtureHub

from amoeba.wire.protocol import VIEW_CALL_PATH_PREFIX, VIEW_SIGN_IN_PATH

PAGE_READERS: Final = 10
#: As often as the page polls.
READ_PERIOD_SECONDS: Final = 5.0
REQUEST_TIMEOUT_SECONDS: Final = 10
LIST_PATH: Final = f"{VIEW_CALL_PATH_PREFIX}list"
SUBJECTS: Final = ("machines", "sessions")


def make_codes(hub: FixtureHub) -> list[str]:
    """One code per reader, from ``amoeba view`` on the first machine."""
    codes: list[str] = []
    for _ in range(PAGE_READERS):
        done = hub.clients[FIRST].run("view", "--no-open")
        assert done.code == 0, done.err
        codes.append(code_of(link_in(done.out)))
    return codes


class PageReader:
    """One signed-in browser: a cookie, and the two reads."""

    def __init__(self, hub: FixtureHub, code: str) -> None:
        self._port = int(urlsplit(f"https://{hub.address}").port or 0)
        self._cert = hub.clients[FIRST].home / "pinned-hub-cert.pem"
        self._origin = f"https://{hub.address}"
        self._code = code
        self._cookie = ""

    def _post(
        self, path: str, body: object, headers: dict[str, str]
    ) -> http.client.HTTPResponse:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.check_hostname = False
        context.load_verify_locations(cafile=Path(self._cert))
        connection = http.client.HTTPSConnection(
            "127.0.0.1", self._port, context=context, timeout=REQUEST_TIMEOUT_SECONDS
        )
        connection.request(
            "POST",
            path,
            json.dumps(body),
            {"Origin": self._origin, "Content-Type": "application/json", **headers},
        )
        return connection.getresponse()

    def sign_in(self) -> None:
        reply = self._post(VIEW_SIGN_IN_PATH, {"code": self._code}, {})
        assert reply.status == 200, (reply.status, reply.read())
        cookie = reply.getheader("Set-Cookie")
        assert cookie, "the sign-in set no cookie"
        self._cookie = cookie.split(";", 1)[0]
        reply.read()

    def read_both(self) -> list[float]:
        """Each list once; the seconds each took. Every reply must be ``done``."""
        seconds: list[float] = []
        for subject in SUBJECTS:
            began = time.monotonic()
            reply = self._post(
                LIST_PATH, {"document": {"subject": subject}}, {"Cookie": self._cookie}
            )
            body = reply.read()
            seconds.append(time.monotonic() - began)
            assert reply.status == 200, (subject, reply.status, body)
            assert json.loads(body)["outcome"] == "done", body
        return seconds


def fewest_reads(load_seconds: float, slowest_read_seconds: float) -> int:
    """The fewest reads every reader together makes in ``load_seconds`` when no read is
    slower than ``slowest_read_seconds``. A cycle is both reads, and lasts the read
    period or the reads themselves, whichever is longer, so the floor holds on a slow
    machine as long as each read keeps its bound."""
    cycle = max(READ_PERIOD_SECONDS, len(SUBJECTS) * slowest_read_seconds)
    return PAGE_READERS * len(SUBJECTS) * int(load_seconds // cycle)


def reader_bodies(
    hub: FixtureHub, codes: list[str], stop_at: float
) -> list[Callable[[], list[float]]]:
    """A body for each code: sign in, then read both lists every period until
    ``stop_at``. The body returns the seconds each read took."""

    def reader(code: str) -> Callable[[], list[float]]:
        def run() -> list[float]:
            page = PageReader(hub, code)
            page.sign_in()
            seconds: list[float] = []
            due = time.monotonic()
            while time.monotonic() < stop_at:
                seconds.extend(page.read_both())
                due += READ_PERIOD_SECONDS
                time.sleep(max(0.0, due - time.monotonic()))
            return seconds

        return run

    return [reader(code) for code in codes]
