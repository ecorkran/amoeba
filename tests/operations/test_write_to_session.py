"""``write_to_session``: the user writes to one session from the page (slice 386)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest
from store.table_rows import all_rows

from amoeba.operations.message_models import MAX_BODY_LENGTH
from amoeba.operations.steps.models_report import REPORT_LINE_MAX_CHARS
from amoeba.operations.user_message_models import (
    WriteToSessionOutcome,
    WriteToSessionRejection,
)
from amoeba.store.programs import remove_member
from amoeba.store.said import SaidRecord, get_said
from amoeba.store.vocabulary import SaidSource, UserMessageState
from amoeba.wire.times import DOOR_VERSION
from operations.message_support import (
    CONFIG,
    RECIPIENT,
    RECIPIENT_NAME,
    message_deps,
    send_request_as_sender,
)
from operations.user_message_rig import (
    ONE,
    STALE,
    TTL,
    TWO,
    UserMessageRig,
    open_user_message_rig,
)

QUESTION = "now or Friday?"
UNKNOWN = "3" * 32


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[UserMessageRig]:
    yield from open_user_message_rig(tmp_path)


def _record(rig: UserMessageRig, number: int) -> SaidRecord:
    with rig.store.read() as transaction:
        record = get_said(transaction, number, rig.now)
    assert record is not None
    return record


def test_it_stores_the_words_the_message_and_one_delivery(rig: UserMessageRig) -> None:
    message = rig.sent("Friday", question=QUESTION)

    assert (message.id, message.said) == ("user:1", 1)
    assert (message.text, message.question) == ("Friday", QUESTION)
    assert (message.member.id, message.member.name) == (RECIPIENT, RECIPIENT_NAME)
    assert (message.session_id, message.machine) == (ONE, "local")
    assert (message.state, message.reply) == (UserMessageState.OPEN, None)
    assert (message.created_at, message.expires_at) == (rig.now, rig.now + TTL)
    record = _record(rig, 1)
    assert (record.text, record.question) == ("Friday", QUESTION)
    assert record.source is SaidSource.PAGE
    assert record.expires_at == rig.now + timedelta(days=CONFIG.said_keep_days)
    assert rig.deliveries() == [(RECIPIENT, ONE, "user:1", "sent")]


def test_the_session_reads_it_and_answers_and_the_other_has_none(
    rig: UserMessageRig,
) -> None:
    sent = rig.sent("Friday", question=QUESTION)

    assert rig.inbox(ONE).user_messages == (sent,)
    assert rig.inbox(TWO).user_messages == ()
    answered = rig.reply(sent.id, text="Will do.").user_message
    assert answered is not None and answered.reply == "Will do."


def test_with_no_question_neither_row_has_one(rig: UserMessageRig) -> None:
    message = rig.sent("Friday")

    assert (message.question, _record(rig, message.said).question) == (None, None)


@pytest.mark.parametrize(
    "text",
    ["x" * MAX_BODY_LENGTH, "  two spaces first, a new line last\n", "é漢🙂"],
    ids=["at-the-limit", "with-space", "not-ascii"],
)
def test_the_text_is_kept_as_typed_in_both_rows(rig: UserMessageRig, text: str) -> None:
    message = rig.sent(text)

    assert message.text == text
    assert _record(rig, message.said).text == text


def test_a_question_at_the_limit_is_stored_whole(rig: UserMessageRig) -> None:
    question = "q" * REPORT_LINE_MAX_CHARS

    assert rig.sent(question=question).question == question


@pytest.mark.parametrize(
    "fields",
    [
        {"text": ""},
        {"text": " \n\t "},
        {"text": "x" * (MAX_BODY_LENGTH + 1)},
        {"text": " " + "x" * MAX_BODY_LENGTH},
        {"text": None},
        {"question": "q" * (REPORT_LINE_MAX_CHARS + 1)},
        {"question": " "},
        {"question": "q", "replaces": "user:1"},
        {"key": "not-a-uuid"},
        {"key": None},
        {"session_id": ONE[:8]},
        {"session_id": ONE.upper().replace("1", "G")},
        {"replaces": "ask-1"},
        {"replaces": "user:0"},
        {"subject": "extra"},
    ],
    ids=str,
)
def test_a_document_of_another_shape_is_malformed(
    rig: UserMessageRig, fields: dict[str, Any]
) -> None:
    before = all_rows(rig.store)

    result = rig.send(**fields)

    assert result.outcome is WriteToSessionOutcome.REJECTED
    assert result.rejection is WriteToSessionRejection.MALFORMED
    assert result.problems and result.message is None
    assert all_rows(rig.store) == before


@pytest.mark.parametrize("session_id", [UNKNOWN, ONE])
def test_a_session_that_has_ended_is_no_such_session(
    rig: UserMessageRig, session_id: str
) -> None:
    rig.later(STALE)
    before = all_rows(rig.store)

    result = rig.send(session_id=session_id)

    assert result.rejection is WriteToSessionRejection.NO_SUCH_SESSION
    assert all_rows(rig.store) == before


def test_a_session_of_a_removed_member_is_no_such_session(rig: UserMessageRig) -> None:
    with rig.store.write() as transaction:
        remove_member(transaction, RECIPIENT, rig.now)
    before = all_rows(rig.store)

    result = rig.send()

    assert result.rejection is WriteToSessionRejection.NO_SUCH_SESSION
    assert all_rows(rig.store) == before


def test_a_session_on_an_older_version_is_behind(rig: UserMessageRig) -> None:
    rig.beat(ONE, door_version=DOOR_VERSION - 1)
    before = all_rows(rig.store)

    result = rig.send()

    assert result.rejection is WriteToSessionRejection.SESSION_BEHIND
    assert all_rows(rig.store) == before


def test_the_same_key_twice_is_one_message(rig: UserMessageRig) -> None:
    key = str(uuid4())
    first = rig.sent(key=key)
    before = all_rows(rig.store)

    assert rig.sent(key=key) == first
    assert rig.sent(key=key.upper()) == first
    assert all_rows(rig.store) == before

    rig.later(STALE)
    again = rig.sent(key=key)
    assert (again.id, again.state) == (first.id, UserMessageState.UNDELIVERED)
    assert all_rows(rig.store) == before


def test_another_key_is_another_message(rig: UserMessageRig) -> None:
    assert rig.sent("Friday").id != rig.sent("Friday").id
    assert len(rig.deliveries()) == 2


def test_a_request_that_names_the_record_does_not_take_its_key(
    rig: UserMessageRig, tmp_path: Path
) -> None:
    key = str(uuid4())
    first = rig.sent(key=key)
    sender = message_deps(tmp_path, rig.clock)
    send_request_as_sender(rig.store, sender, "ask", said=first.said)

    assert rig.sent(key=key).id == first.id
