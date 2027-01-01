"""The user's messages to sessions of ``RECIPIENT``, and calls made by a session, for
the operation tests (slice 386)."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

from cf_fixtures import OUTSIDE_ANY_PROJECT
from hub.call_support import machine_with_token
from store.user_message_support import beat, end_message, read_message, write_message

from amoeba.operations.deps import Deps
from amoeba.operations.message_results import InboxResult, ReplyResult
from amoeba.operations.page_calls import (
    CANCEL_MESSAGE,
    WRITE_TO_SESSION,
    run_page_call,
)
from amoeba.operations.served_types import ServedEdges
from amoeba.operations.user_message_models import (
    CancelMessageResult,
    UserMessageView,
    WriteToSessionOutcome,
    WriteToSessionResult,
)
from amoeba.store.deliveries import write_delivery
from amoeba.store.machines import (
    ActingMachine,
    act_as_local,
    acting_machine_name,
)
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import get_session
from amoeba.store.store import Store
from amoeba.store.user_messages import UserMessage
from amoeba.store.vocabulary import (
    DeliveryEvent,
    ReportSource,
    SessionState,
    UserMessageState,
)
from amoeba.wire.times import DOOR_VERSION
from operations.message_placed import inbox, reply
from operations.message_support import (
    CONFIG,
    RECIPIENT,
    RECIPIENT_NAME,
    message_cf,
    message_deps,
    open_message_store,
)
from operations.release_support import SettableClock
from operations.set_up_support import DIRECTORY

ONE = "1" * 32
TWO = "2" * 32
STALE = timedelta(seconds=CONFIG.session_stale_seconds)
TTL = timedelta(hours=CONFIG.request_open_ttl_hours)


@dataclass
class UserMessageRig:
    """A store with two live sessions of ``RECIPIENT``, and a clock."""

    store: Store
    deps: Deps
    clock: SettableClock = field(default_factory=SettableClock)

    @property
    def now(self) -> datetime:
        return self.clock.now

    def later(self, step: timedelta) -> None:
        self.clock.now += step

    def beat(self, *sessions: str, **fields: Any) -> None:
        """A heartbeat now of each session, ``RECIPIENT``'s unless said."""
        with self.store.write() as transaction:
            for session_id in sessions:
                values: dict[str, Any] = {"member_id": RECIPIENT, "now": self.now}
                beat(transaction, session_id, **(values | fields))

    def reports_from(self, conversation: str, session_id: str = ONE) -> None:
        """The session's hook has just reported from the conversation."""
        with self.store.write() as transaction:
            session = get_session(transaction, session_id)
            assert session is not None
            add_report(
                transaction,
                session,
                state=SessionState.WAITING,
                line=None,
                source=ReportSource.HOOK,
                hook_order=1,
                conversation_id=conversation,
                now=self.now,
            )

    def write(self, text: str = "Friday", session_id: str = ONE, **fields: Any) -> str:
        """The user's message and its delivery, as the page's call stores them."""
        with self.store.write() as transaction:
            values: dict[str, Any] = {
                "member_id": RECIPIENT,
                "machine": acting_machine_name(transaction),
                "now": self.now,
                "ttl": TTL,
            }
            message_id = write_message(
                transaction, text, session_id=session_id, **(values | fields)
            )
            write_delivery(
                transaction,
                RECIPIENT,
                message_id,
                DeliveryEvent.SENT,
                self.now,
                session_id=session_id,
            )
        return message_id

    def as_another_machine(self) -> None:
        """Every call from here on comes with another machine's token."""
        owner_id = act_as_local(self.store).owner_id
        with self.store.write() as transaction:
            machine_with_token(transaction, "desktop", "d" * 64, self.now)
            row = transaction.execute(
                "SELECT machine_id FROM machines WHERE name = 'desktop'"
            ).fetchone()
        self.store.act_as(ActingMachine(machine_id=row[0], owner_id=owner_id))

    def end(self, message_id: str, state: UserMessageState) -> UserMessage:
        with self.store.write() as transaction:
            return end_message(transaction, message_id, state, self.now)

    def stored(self, message_id: str) -> UserMessage:
        with self.store.read() as transaction:
            return read_message(transaction, message_id, self.now)

    def inbox(self, session_id: str | None = ONE, **fields: Any) -> InboxResult:
        """``inbox`` called by a session of ``RECIPIENT``, or as ``fields`` say."""
        document = {"member": RECIPIENT_NAME, **fields}
        return inbox(
            self.store,
            document,
            directory=DIRECTORY,
            deps=self.deps,
            session_id=session_id,
        )

    def on_page(self, name: str, document: object) -> Any:
        """The page's call ``name``, as a sign-in makes it."""
        edges = ServedEdges(self.clock, lambda: CONFIG, DOOR_VERSION)
        return run_page_call(name, self.store, document, edges)

    def send(
        self, text: str = "Friday", session_id: str = ONE, **fields: Any
    ) -> WriteToSessionResult:
        """``write_to_session``, with a key of its own unless ``fields`` has one."""
        document = {
            "session": session_id,
            "text": text,
            "key": str(uuid4()),
            **fields,
        }
        result = self.on_page(WRITE_TO_SESSION, document)
        assert isinstance(result, WriteToSessionResult)
        return result

    def sent(self, *args: Any, **fields: Any) -> UserMessageView:
        """``send``, which must succeed."""
        result = self.send(*args, **fields)
        assert result.outcome is WriteToSessionOutcome.SENT, result
        assert result.message is not None
        return result.message

    def drop(self, message_id: str) -> CancelMessageResult:
        """``cancel_message``."""
        result = self.on_page(CANCEL_MESSAGE, {"id": message_id})
        assert isinstance(result, CancelMessageResult)
        return result

    def deliveries(self) -> list[tuple[object, ...]]:
        """Each delivery's member, session, message and event, in order."""
        with self.store.read() as transaction:
            return [
                tuple(row)
                for row in transaction.execute(
                    "SELECT member_id, session_id, message_id, event FROM deliveries "
                    "ORDER BY seq"
                )
            ]

    def reply(
        self,
        message_id: str,
        action: str = "answer",
        session_id: str | None = ONE,
        **fields: Any,
    ) -> ReplyResult:
        document = {
            "id": message_id,
            "action": action,
            "member": RECIPIENT_NAME,
            **fields,
        }
        return reply(
            self.store,
            CONFIG,
            document,
            directory=DIRECTORY,
            deps=self.deps,
            session_id=session_id,
        )


def open_user_message_rig(tmp_path: Path) -> Iterator[UserMessageRig]:
    clock = SettableClock()
    # A directory in no project, so the caller is the one ``member`` names.
    deps = message_deps(tmp_path, clock, message_cf(OUTSIDE_ANY_PROJECT))
    for store in open_message_store(tmp_path):
        rig = UserMessageRig(store, deps, clock)
        rig.beat(ONE, TWO)
        yield rig
