"""The user's messages for the activity tests: one in every state (slice 386, D7)."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Final

from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ActivityEvent, UserMessageState
from store.activity_expected import ExpectedLine, line
from store.activity_world import (
    BETA,
    BOTH,
    DESKTOP,
    HEIR,
    LOCAL,
    OLD,
    PROGRAMS_OF,
    READ_AT,
    TWO,
    at,
    write_on,
)
from store.user_message_support import beat, end_message, write_message

#: Live when the list is read, and gone by then with no row.
LIVE_SESSION: Final = "s-live"
GONE_SESSION: Final = "s-gone"
#: Past ``READ_AT``, so an open message is still open then.
LONG: Final = timedelta(days=20)


def message_to(
    transaction: Transaction,
    text: str,
    now: datetime,
    *,
    member: str = TWO,
    machine: str = DESKTOP,
    session: str = LIVE_SESSION,
    question: str | None = "now or Friday?",
) -> str:
    """The user's message to a session; its id."""
    return write_message(
        transaction,
        text,
        session_id=session,
        member_id=member,
        machine=machine,
        question=question,
        now=now,
        ttl=LONG,
    )


def seed_messages(store: Store) -> list[ExpectedLine]:
    """A message in every state, and an open one whose session is gone, which reads as
    undelivered; their lines, newest first. They are sent from minute 30 and end from
    minute 40."""
    with write_on(store, DESKTOP) as transaction:
        beat(transaction, LIVE_SESSION, member_id=TWO, now=READ_AT)
    with store.write() as transaction:
        opened = message_to(transaction, "open", at(30))
        left = message_to(transaction, "left", at(31), session=GONE_SESSION)
        answered = message_to(transaction, "answered", at(32), question=None)
        cancelled = message_to(
            transaction, "cancelled", at(33), member=BOTH, machine=LOCAL
        )
        expired = message_to(transaction, "expired", at(34))
        undelivered = message_to(
            transaction,
            "undelivered",
            at(35),
            member=HEIR,
            machine=OLD,
            session=GONE_SESSION,
        )
        state = UserMessageState
        end_message(transaction, answered, state.ANSWERED, at(40))
        end_message(transaction, cancelled, state.CANCELLED, at(41))
        end_message(transaction, expired, state.EXPIRED, at(42))
        end_message(transaction, undelivered, state.UNDELIVERED, at(43))

    sent, ended = ActivityEvent.MESSAGE_SENT, ActivityEvent.MESSAGE_ENDED
    of_both = PROGRAMS_OF[BOTH]
    return [
        line(ended, undelivered, at(43), [HEIR], [BETA], OLD),
        line(ended, expired, at(42), [TWO], [BETA], DESKTOP),
        line(ended, cancelled, at(41), [BOTH], of_both, LOCAL),
        line(ended, answered, at(40), [TWO], [BETA], DESKTOP),
        line(sent, undelivered, at(35), [HEIR], [BETA], OLD),
        line(sent, expired, at(34), [TWO], [BETA], DESKTOP),
        line(sent, cancelled, at(33), [BOTH], of_both, LOCAL),
        line(sent, answered, at(32), [TWO], [BETA], DESKTOP),
        line(sent, left, at(31), [TWO], [BETA], DESKTOP),
        line(sent, opened, at(30), [TWO], [BETA], DESKTOP),
    ]
