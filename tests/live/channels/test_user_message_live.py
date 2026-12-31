"""The user writes to a live Claude Code session from Amoeba's page (slice 386, 16.1).

The session gets no prompt at all: what it knows of the message is what the channel
event and ``inbox`` tell it, and it answers with ``reply``. The page is a signed-in
caller of ``amoeba view --no-open``, which sends what ``page/`` sends.

The home, the Context Forge data directory and the checkout are in the test's own
temporary directory; ``ClaudeSession`` removes what Claude Code keeps of the session,
found by the session's id.
"""

from __future__ import annotations

import secrets
import uuid
from typing import Any, Final

from browser.page_support import running_view

from live.channels.harness import (
    INBOX_CALL_WAIT_SECONDS,
)
from live.channels.signed_in_page import HEARTBEAT_WAIT, SignedInPage, confirm_push
from live.channels.world import (
    ChannelWorld,
    session_in,
    wait_for_log,
    wait_until,
)
from live.claude_sessions import transcripts_of
from live.pause.harness import AMOEBA

REPLY_TOOL: Final = "mcp__amoeba__reply"
#: The event, the ``inbox`` call and the answer: two model turns.
ANSWER_WAIT_SECONDS: Final = 2 * INBOX_CALL_WAIT_SECONDS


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
        confirm_push(channel_world, session)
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
