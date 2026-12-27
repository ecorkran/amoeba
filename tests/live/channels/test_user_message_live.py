"""The user writes to a live Claude Code session from Amoeba's page (slice 386, 16.1).

The session gets no prompt at all: what it knows of the message is what the channel
event and ``inbox`` tell it, and it answers with ``reply``. The page is a signed-in
caller of ``amoeba view --no-open``, which sends what ``page/`` sends.

The home, the Context Forge data directory and the checkout are in the test's own
temporary directory; ``ClaudeSession`` removes what Claude Code keeps of the session,
found by the session's id.
"""

from __future__ import annotations

import http.client
import json
import secrets
import uuid
from collections.abc import Mapping
from typing import Any, Final
from urllib.parse import urlsplit

from browser.page_support import code_of, running_view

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
    session_in,
    sessions_of,
    wait_for_log,
    wait_until,
)
from live.claude_sessions import transcripts_of
from live.pause.harness import AMOEBA, run_amoeba

REPLY_TOOL: Final = "mcp__amoeba__reply"
REQUEST_TIMEOUT_SECONDS: Final = 30
HEARTBEAT_WAIT: Final = TIMINGS["session_heartbeat_seconds"] + STALE_MARGIN_SECONDS
#: The event, the ``inbox`` call and the answer: two model turns.
ANSWER_WAIT_SECONDS: Final = 2 * INBOX_CALL_WAIT_SECONDS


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


def _confirm_push(world: ChannelWorld, session: ClaudeSession) -> None:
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


def test_user_message_is_told_read_and_answered(channel_world: ChannelWorld) -> None:
    session, log, _ = session_in(
        channel_world,
        channel_world.forge.repo,
        "user-message",
        more_tools=(REPLY_TOOL,),
    )
    word = f"heron-{secrets.token_hex(4)}"
    text = f"Which word do I give you here: {word}? Answer with that word only."
    session.start()
    try:
        _confirm_push(channel_world, session)
        with running_view(str(AMOEBA), channel_world.forge.environ) as (_, link):
            page = SignedInPage(link)
            [listed] = page.call("list", {"subject": "sessions"})["sessions"]
            session_id = listed["session_id"]
            written = page.call(
                "write_to_session",
                {
                    "session": session_id,
                    "text": text,
                    "question": None,
                    "key": str(uuid.uuid4()),
                    "replaces": None,
                },
            )
            assert written["outcome"] == "sent", written
            message_id = written["message"]["id"]
            assert written["message"]["state"] == "open"

            def shown() -> dict[str, Any]:
                [message] = page.call("session", {"session": session_id})["messages"]
                assert message["id"] == message_id
                return dict(message)

            wait_until(
                session,
                lambda: shown()["state"] == "answered",
                f"{message_id} to be answered",
                ANSWER_WAIT_SECONDS,
            )
            answered = shown()
        assert answered["text"] == text
        assert word in answered["reply"]
        wait_for_log(session, log, "tool reply called", HEARTBEAT_WAIT)
    finally:
        session.terminate()
    assert transcripts_of(session.session_id) == []
