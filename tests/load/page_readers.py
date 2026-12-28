"""Page readers for the door load case (slices 380, 382, 383, 384 and 385).

A page reader is a browser's traffic without the browser: it signs in with its own
one-time code over HTTPS, then makes the page's reads every five seconds with its
cookie and its ``Origin``, as ``page/`` does.

The page has five parts and reads only the one on screen, so each reader stays on one
part, ``READERS_PER_PART`` on each: the board's two lists; one session with the most
words it can hold; what needs the PM, which takes in both machines' reports; the
activity's unread answers and cases, its list narrowed by a member with no rows, the
dearest filter there is, and its list of cases; and the five reads of how Amoeba is set
up, with both machines' rules reports at their size limit. A slice that adds a part adds
its readers, and one that adds a read to a part adds it to that part's.

More than a page asks for measured the CI runner and not the hub: calls queued when
readers read every second (0.5.0, 0.5.3, #59), and were refused as too many at once
when every reader read all five parts together (385).
"""

from __future__ import annotations

import http.client
import json
import ssl
import threading
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import partial
from pathlib import Path
from typing import Any, Final
from urllib.parse import urlsplit

from browser.page_support import code_of, link_in
from hub_fixture import FIRST, FixtureHub

from amoeba.operations.said_models import SAID_QUESTION_MAX_CHARS, SAID_TEXT_MAX_CHARS
from amoeba.operations.session_models import SESSION_LIST_LIMIT
from amoeba.store.models import Session
from amoeba.store.said import NewSaid, record_said
from amoeba.store.session_reports import add_report
from amoeba.store.store import Store
from amoeba.store.vocabulary import ReportSource, SessionState
from amoeba.wire.protocol import VIEW_CALL_PATH_PREFIX, VIEW_SIGN_IN_PATH
from amoeba.wire.times import DOOR_VERSION
from load.activity_load import (
    QUIET_DOCUMENT,
    UNREAD_DOCUMENT,
    check_quiet,
    check_unread,
)
from load.case_load import CASES_DOCUMENT, check_cases
from load.door_load_support import SESSION_CLIENT, load_session_id, session_member
from load.known_load import KNOWN_DOCUMENTS, check_known

#: The page's parts, and the readers that stay on each.
PARTS: Final = 5
READERS_PER_PART: Final = 2
PAGE_READERS: Final = PARTS * READERS_PER_PART
#: As often as the page polls.
READ_PERIOD_SECONDS: Final = 5.0
REQUEST_TIMEOUT_SECONDS: Final = 10
LIST_PATH: Final = f"{VIEW_CALL_PATH_PREFIX}list"
SESSION_PATH: Final = f"{VIEW_CALL_PATH_PREFIX}session"
NEEDS_YOU_PATH: Final = f"{VIEW_CALL_PATH_PREFIX}needs_you"
ACTIVITY_PATH: Final = f"{VIEW_CALL_PATH_PREFIX}activity"
#: What is unread, the quiet member's lines and the cases.
ACTIVITY_READS_PER_CYCLE: Final = 3
SUBJECTS: Final = ("machines", "sessions")
#: The number, among the load's sessions, of the one whose page is read.
READ_SESSION: Final = 0
READ_CONVERSATION: Final = "load-read-conversation"
#: The board's two lists by one reader, and the session's page by another.
READS_PER_CYCLE: Final = len(SUBJECTS) + 1


def seed_read_session(store: Store) -> None:
    """The heaviest page a session can have: as many of the user's words as it shows,
    each of the greatest length, and the report that ties them to the session."""
    now = datetime.now(UTC)
    member = session_member(READ_SESSION)
    session = Session(
        session_id=load_session_id(READ_SESSION),
        member_id=member,
        client=SESSION_CLIENT,
        directory=f"/work/{member}/session-{READ_SESSION}",
        started_at=now,
        heartbeat_at=now,
        push_confirmed_at=None,
        client_version="1.2.3",
        door_version=DOOR_VERSION,
    )
    with store.write() as transaction:
        add_report(
            transaction,
            session,
            state=SessionState.WORKING,
            line="the report that names the conversation",
            source=ReportSource.AGENT,
            hook_order=None,
            conversation_id=READ_CONVERSATION,
            now=now,
        )
        for number in range(SESSION_LIST_LIMIT):
            record_said(
                transaction,
                NewSaid(
                    session_id=READ_CONVERSATION,
                    entry_uuid=f"load-read-{number}",
                    project_id=member,
                    directory=session.directory,
                    text="w" * SAID_TEXT_MAX_CHARS,
                    text_cut=True,
                    question="q" * SAID_QUESTION_MAX_CHARS,
                    question_cut=True,
                ),
                now=now,
                expires_at=now + timedelta(days=1),
            )


def make_codes(hub: FixtureHub, pages: int) -> list[str]:
    """One code for each of ``pages``, from ``amoeba view`` on the first machine."""
    codes: list[str] = []
    for _ in range(pages):
        done = hub.clients[FIRST].run("view", "--no-open")
        assert done.code == 0, done.err
        codes.append(code_of(link_in(done.out)))
    return codes


class PageReader:
    """One signed-in browser: a cookie, and the page's reads."""

    def __init__(self, hub: FixtureHub, code: str) -> None:
        self._port = int(urlsplit(f"https://{hub.address}").port or 0)
        self._cert = hub.clients[FIRST].home / "pinned-hub-cert.pem"
        self._origin = f"https://{hub.address}"
        self._code = code
        self._cookie = ""
        self._signing_in = threading.Lock()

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
        """Sign in with the reader's code, once however many of its reads ask."""
        with self._signing_in:
            if not self._cookie:
                self._sign_in()

    def _sign_in(self) -> None:
        reply = self._post(VIEW_SIGN_IN_PATH, {"code": self._code}, {})
        assert reply.status == 200, (reply.status, reply.read())
        cookie = reply.getheader("Set-Cookie")
        assert cookie, "the sign-in set no cookie"
        self._cookie = cookie.split(";", 1)[0]
        reply.read()

    def call(
        self, path: str, document: Mapping[str, object]
    ) -> tuple[float, dict[str, Any]]:
        """One call: the seconds it took, and its result. It must be ``done``."""
        began = time.monotonic()
        reply = self._post(path, {"document": document}, {"Cookie": self._cookie})
        body = reply.read()
        took = time.monotonic() - began
        assert reply.status == 200, (document, reply.status, body[:500])
        parsed = json.loads(body)
        assert parsed["outcome"] == "done", body[:500]
        return took, parsed["result"]

    def read_board(self) -> list[float]:
        """Each of the board's lists once; the seconds each took."""
        seconds: list[float] = []
        for subject in SUBJECTS:
            took, _ = self.call(LIST_PATH, {"subject": subject})
            seconds.append(took)
        return seconds

    def read_session(self) -> list[float]:
        """The session's page once; the seconds it took."""
        took, shown = self.call(
            SESSION_PATH, {"session": load_session_id(READ_SESSION)}
        )
        # Every word came whole, so the read was the heaviest one there is.
        lengths = [
            (len(word["text"]), len(word["question"])) for word in shown["words"]
        ]
        longest = (SAID_TEXT_MAX_CHARS, SAID_QUESTION_MAX_CHARS)
        assert lengths == [longest] * SESSION_LIST_LIMIT, shown["outcome"]
        return [took]

    def read_needs_you(self) -> list[float]:
        """What needs the PM, once; the seconds it took. Every report was readable."""
        took, shown = self.call(NEEDS_YOU_PATH, {})
        problems = [machine["runs_problem"] for machine in shown["machines"]]
        assert problems == [None] * len(problems), problems
        return [took]

    def read_activity(self) -> list[float]:
        """What is unread, a quiet member's lines and the cases; the seconds each
        took."""
        unread_took, unread = self.call(ACTIVITY_PATH, UNREAD_DOCUMENT)
        check_unread(unread)
        quiet_took, quiet = self.call(ACTIVITY_PATH, QUIET_DOCUMENT)
        check_quiet(quiet)
        cases_took, cases = self.call(ACTIVITY_PATH, CASES_DOCUMENT)
        check_cases(cases)
        return [unread_took, quiet_took, cases_took]

    def read_known(self, rules_files: int) -> list[float]:
        """How Amoeba is set up, ``rules_files`` files of rules in it; the seconds each
        of the five reads took."""
        seconds: list[float] = []
        for document in KNOWN_DOCUMENTS:
            took, shown = self.call(LIST_PATH, document)
            check_known(document, shown, rules_files)
            seconds.append(took)
        return seconds


def fewest_reads(
    load_seconds: float,
    slowest_read_seconds: float,
    reads_per_cycle: int = READS_PER_CYCLE,
) -> int:
    """The fewest reads the readers of one part together make in ``load_seconds`` when
    no read is slower than ``slowest_read_seconds``. A cycle is every read, and lasts
    the read period or the reads themselves, whichever is longer, so the floor holds on
    a slow machine as long as each read keeps its bound."""
    cycle = max(READ_PERIOD_SECONDS, reads_per_cycle * slowest_read_seconds)
    return READERS_PER_PART * reads_per_cycle * int(load_seconds // cycle)


@dataclass(frozen=True)
class ReaderBodies:
    """What the readers' threads run. Each body returns the seconds each read took."""

    #: The board's readers and the session's.
    pages: list[Callable[[], list[float]]]
    needs_you: list[Callable[[], list[float]]]
    activity: list[Callable[[], list[float]]]
    known: list[Callable[[], list[float]]]


def reader_bodies(
    hub: FixtureHub, codes: list[str], stop_at: float, rules_files: int
) -> ReaderBodies:
    """One body for each code: sign in, then make the reads of its one part every
    period until ``stop_at``."""

    def repeat(
        page: PageReader, read: Callable[[], list[float]]
    ) -> Callable[[], list[float]]:
        def run() -> list[float]:
            page.sign_in()
            seconds: list[float] = []
            due = time.monotonic()
            while time.monotonic() < stop_at:
                seconds.extend(read())
                due += READ_PERIOD_SECONDS
                time.sleep(max(0.0, due - time.monotonic()))
            return seconds

        return run

    readers = iter([PageReader(hub, code) for code in codes])

    def on(
        read: Callable[[PageReader], list[float]],
    ) -> list[Callable[[], list[float]]]:
        """The bodies of the next readers, which stay on the part ``read`` reads."""
        part = [next(readers) for _ in range(READERS_PER_PART)]
        return [repeat(page, partial(read, page)) for page in part]

    bodies = ReaderBodies(
        pages=on(PageReader.read_board) + on(PageReader.read_session),
        needs_you=on(PageReader.read_needs_you),
        activity=on(PageReader.read_activity),
        known=on(partial(PageReader.read_known, rules_files=rules_files)),
    )
    assert next(readers, None) is None, "a reader is on no part: fix PARTS"
    return bodies
