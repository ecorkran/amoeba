"""What the sessions of the door load case asked and were told (slice 324, 10.1).

Each session's window is in a conversation with questions behind it: half were answered
from a terminal, of which it has a notice, and half on the page, of which it has the
user's message. Some of the sessions wait on the user, and a listed case stands for
some of those. Every session reads its inbox whole while it ticks, and ``needs_you`` is
read once through the door when all of them live. Every text is of the greatest length.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from typing import Any, Final

from hub_fixture import FIRST, FixtureHub
from store.activity_cases import add_case
from store.user_message_support import end_message

from amoeba.client.call import call
from amoeba.operations.message_models import MAX_BODY_LENGTH
from amoeba.operations.needs_you_models import NeedsYouKind
from amoeba.operations.steps.models_report import (
    REPORT_LINE_MAX_CHARS,
    SessionReportRequest,
)
from amoeba.store.case_list import looked_at
from amoeba.store.case_values import CaseClosedReason, CaseNeeds, CaseState
from amoeba.store.models import Session
from amoeba.store.said import record_page_words
from amoeba.store.session_notices import NewNotice, write_notice
from amoeba.store.session_reports import add_report
from amoeba.store.store import Store, Transaction
from amoeba.store.user_messages import NewUserMessage, insert_user_message
from amoeba.store.vocabulary import (
    Door,
    NoticeEvent,
    ReportSource,
    SessionState,
    UserMessageState,
)
from amoeba.wire.protocol import SESSION_BODY_KEY
from amoeba.wire.times import DOOR_VERSION, TICK_TIMES
from load.door_load_support import (
    FIRST_TICK_POLL_SECONDS,
    MAX_CALL_SECONDS,
    OLD_START,
    SESSION_CLIENT,
    SESSION_LOAD_SECONDS,
    SESSIONS,
    SessionRun,
    client_of,
    load_session_id,
    session_member,
    wait_for_first_tick,
)

#: The sessions a listed case stands for: these, from ``FIRST_ASKING`` on.
FIRST_ASKING: Final = 1
ASKING_SESSIONS: Final = 20
#: As many again wait too, and only an answer they were told of hides them.
TOLD_SESSIONS: Final = 20
#: The answers behind each session: the first half has a notice, the other a message.
ANSWERS_EACH: Final = 20
NOTICES_EACH: Final = ANSWERS_EACH // 2
#: Each session reads its inbox as often as this.
INBOX_PERIOD_SECONDS: Final = 5.0

_QUESTION: Final = "q" * REPORT_LINE_MAX_CHARS
_WORDS: Final = "w" * MAX_BODY_LENGTH
_KEPT: Final = timedelta(days=30)


def window_conversation(number: int) -> str:
    """The conversation that session ``number`` is in, by its reports."""
    return f"load-window-{number}"


def asking_conversation(waiting: int) -> str | None:
    """The conversation of the ``waiting``-th case that is the user's, from 0, when a
    session stands behind it."""
    if waiting >= ASKING_SESSIONS:
        return None
    return window_conversation(FIRST_ASKING + waiting)


def seed_windows(store: Store) -> None:
    """The answers behind each session, and a report of each but the read one's, which
    has its own (``seed_read_session``), and the asking ones' (``asking_bodies``)."""
    now = datetime.now(UTC)
    with store.write() as transaction:
        for number in range(SESSIONS):
            for answered in range(ANSWERS_EACH):
                _answer(transaction, number, answered, now)
        first_told = FIRST_ASKING + ASKING_SESSIONS
        for number in range(first_told, SESSIONS):
            waits = number < first_told + TOLD_SESSIONS
            _report(
                transaction,
                number,
                SessionState.WAITING if waits else SessionState.WORKING,
                now,
            )


def session_from(number: int, now: datetime) -> Session:
    """Session ``number`` as its first tick at ``now`` stores it."""
    member = session_member(number)
    return Session(
        session_id=load_session_id(number),
        member_id=member,
        client=SESSION_CLIENT,
        directory=f"/work/{member}/session-{number}",
        started_at=now,
        heartbeat_at=now,
        push_confirmed_at=None,
        client_version="1.2.3",
        door_version=DOOR_VERSION,
    )


def _report(
    transaction: Transaction, number: int, state: SessionState, now: datetime
) -> None:
    add_report(
        transaction,
        session_from(number, now),
        state=state,
        line=_QUESTION,
        source=ReportSource.HOOK,
        hook_order=1,
        conversation_id=window_conversation(number),
        now=now,
    )


def _answer(
    transaction: Transaction, number: int, answered: int, now: datetime
) -> None:
    """A case of the session's conversation that was answered, and what told it so."""
    by_notice = answered < NOTICES_EACH
    member = session_member(number)
    key = f"load-answer-{number}-{answered}"
    said = (
        None
        if by_notice
        else record_page_words(
            transaction, _WORDS, _QUESTION, key, now=OLD_START, expires_at=now + _KEPT
        )
    )
    case_id = add_case(
        transaction,
        CaseState.CLOSED,
        OLD_START + timedelta(minutes=answered),
        member=member,
        machine=FIRST,
        conversation=window_conversation(number),
        expires_at=now + _KEPT,
        needs=CaseNeeds.DECISION.value,
        question=_QUESTION,
        closed_reason=CaseClosedReason.ANSWERED.value,
        closed_via=(Door.PAGE if said else Door.CLI).value,
        closed_words=_WORDS,
        closed_said=said,
    )
    if said is None:
        notice = NewNotice(
            case_id=case_id,
            event=NoticeEvent.ANSWERED,
            member_id=member,
            session_id=load_session_id(number),
            machine=FIRST,
            question=_QUESTION,
            words=_WORDS,
        )
        write_notice(transaction, notice, now)
        return
    message = NewUserMessage(
        said_id=said,
        key=key,
        member_id=member,
        session_id=load_session_id(number),
        machine=FIRST,
        text=_WORDS,
        question=_QUESTION,
        case_id=case_id,
    )
    message_id = insert_user_message(transaction, message, ttl=_KEPT, now=now)
    # Answered: what a session holds open is the writer's to give (``message_load``).
    end_message(transaction, message_id, UserMessageState.ANSWERED, now)


def asking_bodies(
    hub: FixtureHub, runs: Sequence[SessionRun], stop_at: float
) -> list[Callable[[], list[float]]]:
    """Each asking session's report that it waits, which names its conversation. It
    comes once the session was told of the message that the page writes to every one
    (``message_load``): written later, that message would close the case."""

    def asking(number: int) -> Callable[[], list[float]]:
        def reporting() -> list[float]:
            client, cert = client_of(hub, FIRST)
            while not runs[number].told and time.monotonic() < stop_at:
                time.sleep(FIRST_TICK_POLL_SECONDS)
            request = SessionReportRequest(
                session_id=load_session_id(number),
                client_process=None,
                state=SessionState.WAITING,
                line=_QUESTION,
                hook_order=None,
                here=None,
                conversation=window_conversation(number),
            )
            document = request.model_dump(mode="json")
            began = time.monotonic()
            reply = call(client, cert, "session_report", document, TICK_TIMES)
            assert reply["outcome"] == "recorded", reply
            return [time.monotonic() - began]

        return reporting

    return [asking(FIRST_ASKING + each) for each in range(ASKING_SESSIONS)]


def inbox_body(
    hub: FixtureHub, number: int, run: SessionRun, stop_at: float
) -> Callable[[], list[float]]:
    """Session ``number`` reads its inbox without ``since`` every
    ``INBOX_PERIOD_SECONDS`` until ``stop_at``, the sessions in turn within the period;
    the seconds each read took. Each has every notice, whole."""
    member = session_member(number)
    caller = {
        "here": {"project_id": member},
        SESSION_BODY_KEY: load_session_id(number),
    }

    def reading() -> list[float]:
        client, cert = client_of(hub, FIRST)
        seconds: list[float] = []
        wait_for_first_tick(run, stop_at)
        time.sleep(INBOX_PERIOD_SECONDS * number / SESSIONS)
        due = time.monotonic()
        while time.monotonic() < stop_at:
            began = time.monotonic()
            listed: dict[str, Any] = call(
                client,
                cert,
                "inbox",
                {},
                TICK_TIMES,
                extra=caller,
            )
            seconds.append(time.monotonic() - began)
            assert listed["outcome"] == "listed", listed
            lengths = [len(notice["words"]) for notice in listed["amoeba_notices"]]
            assert lengths == [MAX_BODY_LENGTH] * NOTICES_EACH, lengths
            due += INBOX_PERIOD_SECONDS
            time.sleep(max(0.0, due - time.monotonic()))
        return seconds

    return reading


def hold_inbox_bounds(took: list[float]) -> None:
    """No read was slow, and the sessions kept reading to the end."""
    expected = SESSIONS * SESSION_LOAD_SECONDS / INBOX_PERIOD_SECONDS
    assert len(took) >= expected / 2
    assert max(took) < MAX_CALL_SECONDS


def wait_until_asked(asked: Sequence[float], errors: Sequence[object]) -> None:
    """Return once every asking session's report was answered. A slow runner is still
    writing the messages that these reports wait for when the load is nearly over."""
    give_up = time.monotonic() + SESSION_LOAD_SECONDS
    while len(asked) < ASKING_SESSIONS:
        assert not errors, errors
        assert time.monotonic() < give_up, f"{len(asked)} of {ASKING_SESSIONS} asked"
        time.sleep(FIRST_TICK_POLL_SECONDS)


def read_with_every_window(hub: FixtureHub, waiting: int) -> float:
    """``needs_you`` through the door while every session lives; the seconds it took.
    All ``waiting`` cases are listed, those of the asking sessions with their session,
    and no session is an entry of its own: a case or an answer stands for each."""
    client, cert = client_of(hub, FIRST)
    began = time.monotonic()
    shown: dict[str, Any] = call(client, cert, "needs_you", {}, TICK_TIMES)
    took = time.monotonic() - began
    cases = [each for each in shown["entries"] if each["kind"] == NeedsYouKind.CASE]
    assert len(cases) == waiting, (len(cases), waiting)
    windows = {
        each["case"]["session"]["session_id"]
        for each in cases
        if each["case"]["session"] is not None
    }
    asking = range(FIRST_ASKING, FIRST_ASKING + ASKING_SESSIONS)
    missing = {load_session_id(number) for number in asking} ^ windows
    assert not missing, missing
    alone = [each for each in shown["entries"] if each["kind"] == NeedsYouKind.SESSION]
    assert not alone, alone[0]
    return took


def time_looked_at(store: Store, look_ups_each: int) -> float:
    """The seconds the one statement takes that reads what was looked up for every
    listed case, beside nothing else."""
    with store.read() as transaction:
        waiting = [
            int(row[0])
            for row in transaction.execute(
                "SELECT case_id FROM cases WHERE state = ? AND mandate_id IS NULL",
                (CaseState.FOR_PM.value,),
            )
        ]
        began = time.monotonic()
        found = looked_at(transaction, waiting)
        took = time.monotonic() - began
    assert len(found) == len(waiting) > 0
    assert {len(each) for each in found.values()} == {look_ups_each}
    return took
