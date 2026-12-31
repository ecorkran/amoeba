"""The page of a real session's user, without the browser (slices 386 and 324)."""

from __future__ import annotations

import http.client
import json
from collections.abc import Mapping
from typing import Any, Final
from urllib.parse import urlsplit

from browser.page_support import code_of

from amoeba.wire.protocol import VIEW_CALL_PATH_PREFIX, VIEW_SIGN_IN_PATH
from live.channels.harness import (
    INBOX_CALL_WAIT_SECONDS,
    STALE_MARGIN_SECONDS,
    STARTUP_SCREEN_WAIT_SECONDS,
    ClaudeSession,
)
from live.channels.world import (
    FORGE,
    TIMINGS,
    ChannelWorld,
    sessions_of,
    wait_until,
)
from live.pause.harness import run_amoeba

REQUEST_TIMEOUT_SECONDS: Final = 30
HEARTBEAT_WAIT: Final = TIMINGS["session_heartbeat_seconds"] + STALE_MARGIN_SECONDS


class SignedInPage:
    """The page of a machine with no hub, without the browser: it signs in with the
    link's code and makes calls with its cookie and its ``Origin``."""

    def __init__(self, link: str) -> None:
        address = urlsplit(link)
        self._address = address.netloc
        self._origin = f"{address.scheme}://{address.netloc}"
        reply, _ = self._post(VIEW_SIGN_IN_PATH, {"code": code_of(link)}, {})
        cookie = reply.getheader("Set-Cookie")
        assert cookie, "the sign-in set no cookie"
        self._cookie = cookie.split(";", 1)[0]

    def call(self, operation: str, document: Mapping[str, object]) -> dict[str, Any]:
        _, body = self._post(
            f"{VIEW_CALL_PATH_PREFIX}{operation}",
            {"document": document},
            {"Cookie": self._cookie},
        )
        parsed = json.loads(body)
        assert parsed["outcome"] == "done", body
        result: dict[str, Any] = parsed["result"]
        return result

    def _post(
        self, path: str, body: object, headers: Mapping[str, str]
    ) -> tuple[http.client.HTTPResponse, bytes]:
        connection = http.client.HTTPConnection(
            self._address, timeout=REQUEST_TIMEOUT_SECONDS
        )
        try:
            connection.request(
                "POST",
                path,
                json.dumps(body),
                {"Origin": self._origin, "Content-Type": "application/json", **headers},
            )
            reply = connection.getresponse()
            read = reply.read()
        finally:
            connection.close()
        assert reply.status == 200, (path, reply.status, read[:500])
        return reply, read


def confirm_push(world: ChannelWorld, session: ClaudeSession) -> None:
    """Wait for the session, then for its push to be confirmed: it reads a note that
    asks for nothing."""
    wait_until(
        session,
        lambda: bool(sessions_of(world, FORGE)),
        "a live session under cf-s",
        STARTUP_SCREEN_WAIT_SECONDS,
    )
    sent = run_amoeba(
        world.squadron,
        *("send", "--note", "--to", FORGE, "--id", "sq-note-1"),
        *("--subject", "For your information"),
        *("--body", "A test of the channel. Nothing to do."),
    )
    assert sent.returncode == 0, sent.stderr + sent.stdout
    wait_until(
        session,
        lambda: any(s["push_confirmed_at"] for s in sessions_of(world, FORGE)),
        "push_confirmed_at in status -j",
        INBOX_CALL_WAIT_SECONDS + HEARTBEAT_WAIT,
    )
