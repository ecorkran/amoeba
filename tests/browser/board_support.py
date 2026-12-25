"""The board the browser tests read: five sessions on two machines, one in each state,
two of them in one checkout, each with its own conversation (slice 382, D1, D6)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Final

from hub_fixture import FIRST, SECOND, FixtureHub
from store.decision_support import CORE, LINT, NAMES, TOOLS, TRADING, seed_programs

from amoeba.operations.here_document import HereCaller
from amoeba.operations.steps.models_report import SessionReportRequest
from amoeba.operations.steps.models_said import SaidEntry, SaidRecordRequest
from amoeba.operations.steps.models_session import SessionTickRequest
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import get_session
from amoeba.store.store import Store
from amoeba.store.vocabulary import ReportSource, SessionState
from amoeba.wire.protocol import SessionIdentity
from browser.page_support import SESSION_CLIENT, call_step, second_machine_checkout


@dataclass(frozen=True)
class BoardSession:
    """One session of the board, and the conversation its reports and words name."""

    machine: str
    member: str
    program: str
    session_id: str
    directory: str
    conversation: str

    @property
    def member_name(self) -> str:
        return NAMES[self.member]

    @property
    def href(self) -> str:
        """The address its card leads to."""
        return f"#/session/{self.session_id}"


SHARED_CHECKOUT: Final = f"/work/{CORE}"
#: The first two run in one checkout.
WAITING: Final = BoardSession(
    FIRST, CORE, TRADING, "a1" * 16, SHARED_CHECKOUT, "conversation-waiting"
)
WORKING: Final = BoardSession(
    FIRST, CORE, TRADING, "a2" * 16, SHARED_CHECKOUT, "conversation-working"
)
SILENT: Final = BoardSession(
    SECOND, LINT, TOOLS, "b1" * 16, f"/work/{LINT}/silent", "conversation-silent"
)
IDLE: Final = BoardSession(
    SECOND, LINT, TOOLS, "b2" * 16, f"/work/{LINT}/idle", "conversation-idle"
)
NO_REPORT: Final = BoardSession(
    FIRST, LINT, TOOLS, "c1" * 16, f"/work/{LINT}", "conversation-none"
)
#: In the board's order.
ALL_SESSIONS: Final = (WAITING, WORKING, SILENT, IDLE, NO_REPORT)

WAITING_LINE: Final = "Merge the parser now, or wait for the release?"
WORKING_LINE: Final = "Writing the ledger's tests"
SILENT_LINE: Final = "Reading the plan"
IDLE_LINE: Final = "Done: the notes are committed"
WAITING_WORD: Final = "Look at the parser first."
WORKING_WORD: Final = "Then write the ledger."
#: Longer ago than the shipped ``session_silent_seconds`` (an hour).
SILENT_FOR: Final = timedelta(hours=2)


def seed_board(hub: FixtureHub) -> None:
    """Every session of ``ALL_SESSIONS`` live and in its state, and a word of the user's
    from each of the two in one checkout. The hub is serving when this returns."""
    hub.stop()
    hub.seed(seed_programs, FIRST)
    hub.seed(second_machine_checkout, SECOND)
    hub.start()
    for session in ALL_SESSIONS:
        tick(hub, session)
    hub.stop()
    hub.seed(_old_working_report, SECOND)
    hub.start()
    report(hub, WAITING, SessionState.WAITING, WAITING_LINE)
    report(hub, WORKING, SessionState.WORKING, WORKING_LINE)
    report(hub, IDLE, SessionState.IDLE, IDLE_LINE)
    say(hub, WAITING, WAITING_WORD)
    say(hub, WORKING, WORKING_WORD)


def _old_working_report(store: Store) -> None:
    """``SILENT`` last said it was working ``SILENT_FOR`` ago. The hub stamps a report
    with its own clock, so an old one can only be written while it is stopped."""
    with store.write() as transaction:
        row = get_session(transaction, SILENT.session_id)
        assert row is not None
        add_report(
            transaction,
            row,
            state=SessionState.WORKING,
            line=SILENT_LINE,
            source=ReportSource.AGENT,
            hook_order=None,
            conversation_id=SILENT.conversation,
            now=datetime.now(UTC) - SILENT_FOR,
        )


def _identity(session: BoardSession) -> SessionIdentity:
    return SessionIdentity(
        session.session_id, session.member, SESSION_CLIENT, session.directory
    )


def tick(hub: FixtureHub, session: BoardSession) -> None:
    request = SessionTickRequest(
        here=HereCaller(project_id=session.member),
        session_id=session.session_id,
        client=SESSION_CLIENT,
        directory=session.directory,
        client_version="1.2.3",
        last_seen=None,
        push_confirmed=False,
        client_process=None,
    )
    call_step(hub, session.machine, "session_tick", request, _identity(session))


def report(
    hub: FixtureHub, session: BoardSession, state: SessionState, line: str
) -> None:
    request = SessionReportRequest(
        session_id=session.session_id,
        client_process=None,
        state=state,
        line=line,
        hook_order=None,
        here=None,
        conversation=session.conversation,
    )
    call_step(hub, session.machine, "session_report", request, _identity(session))


def say(hub: FixtureHub, session: BoardSession, words: str) -> None:
    """The user's ``words`` in the session's conversation, as the hook records them."""
    request = SaidRecordRequest(
        session_id=session.conversation,
        here=HereCaller(project_id=session.member),
        directory=session.directory,
        entry=SaidEntry(
            entry_uuid=f"{session.conversation}-{len(words)}",
            text=words,
            text_cut=False,
            question=None,
            question_cut=False,
        ),
    )
    call_step(hub, session.machine, "said_record", request, _identity(session))
