"""One writer for each kind of record the activity list reads (slice 384).

A writer goes through the store's own function. The wake is the exception: a claim
needs a request that asked for it, which would be two more events, so its row goes in by
the store's insert, as ``store.seed`` does.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Final

from amoeba.store import sql_wakes
from amoeba.store.activity_position import ActivityKey
from amoeba.store.answer_values import AnsweringEvidence
from amoeba.store.answers import Settled, add_pm_answer, settle_answered_in
from amoeba.store.message_transitions import StateFields, change_state
from amoeba.store.messages import get_message, insert_request
from amoeba.store.models import QuestionKey, Session
from amoeba.store.notes import NewNote, insert_note
from amoeba.store.question_closing import dismiss_question
from amoeba.store.questions import get_question, insert_question
from amoeba.store.releases import insert_release, release_for_commit
from amoeba.store.row_values import encode_timestamp
from amoeba.store.said import NewSaid, record_page_words, record_said
from amoeba.store.session_reports import add_report
from amoeba.store.standing import give_standing
from amoeba.store.store import Transaction
from amoeba.store.vocabulary import (
    DeliveryEvent,
    Door,
    ReportSource,
    RequestState,
    SessionState,
    StandingReach,
)
from amoeba.wire.times import DOOR_VERSION
from store.activity_world import SAID_EXPIRES, SHARED_PROJECT, START
from store.question_support import ANSWERING_RUN, claimed_question

EVIDENCE: Final = AnsweringEvidence(verdict="yes", reason="cited")
TTL: Final = timedelta(hours=72)


def send(
    transaction: Transaction,
    message_id: str,
    sender: str,
    recipient: str,
    now: datetime,
    subject: str = "A subject",
) -> None:
    insert_request(
        transaction,
        message_id=message_id,
        from_member=sender,
        to_member=recipient,
        parent_id=None,
        parent_depth=None,
        subject=subject,
        body=f"body of {message_id}",
        ttl=TTL,
        now=now,
    )


def end_request(
    transaction: Transaction,
    message_id: str,
    now: datetime,
    state: RequestState = RequestState.DONE,
) -> None:
    message = get_message(transaction, message_id)
    assert message is not None
    fields = (
        StateFields(result=f"result of {message_id}")
        if state is RequestState.DONE
        else StateFields(reason=f"reason of {message_id}")
    )
    change_state(
        transaction, message, state, DeliveryEvent(state.value), None, now, fields
    )


def note(
    transaction: Transaction,
    message_id: str,
    sender: str,
    now: datetime,
    *,
    member: str | None = None,
    program: str | None = None,
    delivered: Sequence[str],
) -> None:
    insert_note(
        transaction,
        NewNote(message_id, sender, member, program, f"note {message_id}", "A body."),
        delivered,
        now,
    )


def dismiss(transaction: Transaction, key: QuestionKey, now: datetime) -> None:
    question = get_question(transaction, key)
    assert question is not None
    assert dismiss_question(transaction, question, "Not needed", now=now)


def as_key(key: QuestionKey) -> ActivityKey:
    return (key.run_id, key.paused_at)


def key_of(number: int | str) -> QuestionKey:
    return QuestionKey(f"run-{number}", encode_timestamp(START))


def ask(
    transaction: Transaction, key: QuestionKey, member: str, now: datetime
) -> QuestionKey:
    """A question Amoeba has taken up."""
    assert insert_question(
        transaction, claimed_question(key, member_id=member), now=now
    )
    return key


def amoeba_answers(transaction: Transaction, key: QuestionKey, now: datetime) -> int:
    settled = settle_answered_in(
        transaction,
        key,
        ANSWERING_RUN,
        answer=f"Amoeba's answer to {key.run_id}",
        cited=("r1",),
        evidence=EVIDENCE,
        gate=lambda _prior: None,
        now=now,
    )
    assert isinstance(settled, Settled)
    return settled.answer_seq


def pm_answers(transaction: Transaction, key: QuestionKey, now: datetime) -> int:
    return add_pm_answer(
        transaction, key, f"the PM's answer to {key.run_id}", now=now, via=Door.CLI
    )


def commit_of(number: int) -> str:
    return f"{number:040x}"


def report_release(
    transaction: Transaction,
    member: str,
    number: int,
    now: datetime,
    version: str | None = None,
) -> int:
    """The new release's ``seq``."""
    commit = commit_of(number)
    insert_release(
        transaction, member, commit, version, f"change {number}", ("cli",), now
    )
    release = release_for_commit(transaction, member, commit)
    assert release is not None
    return release.seq


def give(
    transaction: Transaction,
    ruling: str,
    now: datetime,
    *,
    program: str | None = None,
    member: str | None = None,
) -> int:
    reach = StandingReach.ALL
    if program is not None:
        reach = StandingReach.PROGRAM
    elif member is not None:
        reach = StandingReach.MEMBER
    number, new = give_standing(transaction, ruling, reach, program, member, now)
    assert new
    return number


@dataclass(frozen=True)
class WakeTimes:
    started: datetime
    deadline: datetime


def start_wake(
    transaction: Transaction, wake_id: str, member: str, times: WakeTimes
) -> str:
    """A wake of ``member`` on the acting machine, not ended."""
    acting = transaction.acting("wakes")
    transaction.execute(
        sql_wakes.INSERT_WAKE,
        (
            wake_id,
            member,
            f"/work/{member}",
            "wake-agent",
            encode_timestamp(times.started),
            encode_timestamp(times.deadline),
            None,
            None,
            None,
            None,
            None,
            None,
            acting.owner_id,
            acting.machine_id,
        ),
    )
    return wake_id


def report_session(
    transaction: Transaction,
    session_id: str,
    member: str,
    now: datetime,
    conversation_id: str | None = None,
) -> int:
    """A session's report on the acting machine; its ``report_id``."""
    add_report(
        transaction,
        Session(
            session_id=session_id,
            member_id=member,
            client="claude-code",
            directory=f"/work/{member}",
            started_at=now,
            heartbeat_at=now,
            push_confirmed_at=None,
            client_version="9.9.9",
            door_version=DOOR_VERSION,
        ),
        state=SessionState.WORKING,
        line=f"line of {session_id}",
        source=ReportSource.AGENT,
        hook_order=None,
        conversation_id=conversation_id,
        now=now,
    )
    row = transaction.execute("SELECT MAX(report_id) FROM session_reports").fetchone()
    assert row is not None
    return int(row[0])


def say(
    transaction: Transaction,
    entry: str,
    now: datetime,
    *,
    project: str | None = SHARED_PROJECT,
    conversation: str = "conversation-1",
    words: str = "Yes, go on",
    question: str | None = "Shall I go on?",
    expires_at: datetime = SAID_EXPIRES,
) -> int:
    """The PM's words, typed on the acting machine; the record's number."""
    return record_said(
        transaction,
        NewSaid(
            session_id=conversation,
            entry_uuid=entry,
            project_id=project,
            directory="/work/somewhere",
            text=words,
            text_cut=False,
            question=question,
            question_cut=False,
        ),
        now=now,
        expires_at=expires_at,
    )


def say_on_the_page(
    transaction: Transaction,
    key: str,
    now: datetime,
    *,
    words: str = "Friday",
    question: str | None = "now or Friday?",
) -> int:
    """The PM's words, typed on Amoeba's page; the record's number."""
    return record_page_words(
        transaction, words, question, key, now=now, expires_at=SAID_EXPIRES
    )
