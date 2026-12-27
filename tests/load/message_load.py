"""The user's messages in the door load case (slice 386, 15.3): one page that writes.

It gives every ticking session a message, which nobody answers, so each holds an open
one while it ticks. Then it writes another every second to the session whose page the
readers read. Each message and its question are of the greatest length.
"""

from __future__ import annotations

import sqlite3
import time
from collections.abc import Callable, Sequence
from contextlib import closing
from typing import Final
from uuid import uuid4

from hub_fixture import FixtureHub

from amoeba.operations.message_models import MAX_BODY_LENGTH
from amoeba.operations.page_calls import WRITE_TO_SESSION
from amoeba.operations.steps.models_report import REPORT_LINE_MAX_CHARS
from amoeba.wire.protocol import VIEW_CALL_PATH_PREFIX
from load.door_load_support import SessionRun, load_session_id
from load.page_readers import READ_SESSION, PageReader

WRITE_PATH: Final = f"{VIEW_CALL_PATH_PREFIX}{WRITE_TO_SESSION}"
WRITE_PERIOD_SECONDS: Final = 1.0
#: How often the writer looks whether a session has ticked yet.
FIRST_TICK_POLL_SECONDS: Final = 0.05


def _write(page: PageReader, number: int) -> float:
    """One message to session ``number``; the seconds the call took."""
    document = {
        "session": load_session_id(number),
        "text": "t" * MAX_BODY_LENGTH,
        "question": "q" * REPORT_LINE_MAX_CHARS,
        "key": str(uuid4()),
        "replaces": None,
    }
    took, written = page.call(WRITE_PATH, document)
    assert written["outcome"] == "sent", written
    return took


def writer_body(
    hub: FixtureHub, code: str, runs: Sequence[SessionRun], stop_at: float
) -> Callable[[], list[float]]:
    """The page that writes, until ``stop_at``; the seconds each of its writes took."""

    def writing() -> list[float]:
        page = PageReader(hub, code)
        page.sign_in()
        seconds: list[float] = []
        for number, run in enumerate(runs):
            while not run.replied_at and time.monotonic() < stop_at:
                time.sleep(FIRST_TICK_POLL_SECONDS)
            seconds.append(_write(page, number))
        due = time.monotonic()
        while time.monotonic() < stop_at:
            seconds.append(_write(page, READ_SESSION))
            due += WRITE_PERIOD_SECONDS
            time.sleep(max(0.0, due - time.monotonic()))
        return seconds

    return writing


def sessions_with_an_open_message(hub: FixtureHub) -> int:
    """How many sessions hold one, as stored, on a plain read."""
    with closing(sqlite3.connect(hub.layout.store_path)) as connection:
        row = connection.execute(
            "SELECT COUNT(DISTINCT to_session) FROM messages "
            "WHERE kind = 'user' AND state = 'open'"
        ).fetchone()
    return int(row[0])
