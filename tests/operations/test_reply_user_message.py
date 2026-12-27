"""``reply`` to a message the user wrote on Amoeba's page (slice 386, D3)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from store.message_support import count

from amoeba.operations.message_models import MAX_RESULT_LENGTH, ReplyOutcome
from amoeba.operations.reject_codes import RejectCode
from amoeba.store.messages import get_message
from amoeba.store.vocabulary import RequestState, UserMessageState
from operations.message_placed import cancel, send
from operations.message_support import (
    CONFIG,
    RECIPIENT,
    RECIPIENT_NAME,
    end_request,
    message_deps,
    rejection_rows,
    send_request_as_sender,
)
from operations.set_up_support import DIRECTORY
from operations.user_message_rig import (
    ONE,
    STALE,
    TTL,
    TWO,
    UserMessageRig,
    open_user_message_rig,
)

MINUTE = timedelta(minutes=1)
ANSWER = "Done in 4f0c21e."
#: The actions for a request, each with the text it takes.
REQUEST_ACTIONS = pytest.mark.parametrize(
    ("action", "fields"),
    [("accept", {}), ("decline", {"text": "no"}), ("done", {"text": "did it"})],
)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[UserMessageRig]:
    yield from open_user_message_rig(tmp_path)


def _delivery_count(rig: UserMessageRig) -> int:
    with rig.store.read() as transaction:
        return count(transaction, "deliveries")


def test_an_open_message_is_answered_with_the_text_and_no_delivery(
    rig: UserMessageRig,
) -> None:
    message_id = rig.write("Friday", question="now or Friday?")
    rig.later(MINUTE)
    rig.beat(ONE)

    result = rig.reply(message_id, text=ANSWER)

    assert (result.outcome, result.rejection) == (ReplyOutcome.APPLIED, None)
    assert (result.request, result.problems) == (None, ())
    answered = result.user_message
    assert answered is not None
    assert (answered.id, answered.state) == (message_id, UserMessageState.ANSWERED)
    assert (answered.reply, answered.state_changed_at) == (ANSWER, rig.now)
    assert (answered.text, answered.question) == ("Friday", "now or Friday?")
    stored = rig.stored(message_id)
    assert (stored.state, stored.answer) == (UserMessageState.ANSWERED, ANSWER)
    assert _delivery_count(rig) == 1
    assert rejection_rows(rig.store) == []


def test_an_undelivered_message_takes_the_answer_of_its_session(
    rig: UserMessageRig,
) -> None:
    message_id = rig.write()
    rig.end(message_id, UserMessageState.UNDELIVERED)

    result = rig.reply(message_id, text=ANSWER)

    assert result.outcome is ReplyOutcome.APPLIED
    assert rig.stored(message_id).state is UserMessageState.ANSWERED


def test_a_session_whose_row_went_stale_can_still_answer(rig: UserMessageRig) -> None:
    """The reply's own sweep records the message as undelivered first."""
    message_id = rig.write()
    rig.later(STALE)

    result = rig.reply(message_id, text=ANSWER)

    assert result.outcome is ReplyOutcome.APPLIED
    assert rig.stored(message_id).state is UserMessageState.ANSWERED


@pytest.mark.parametrize(
    "state",
    [
        UserMessageState.ANSWERED,
        UserMessageState.CANCELLED,
        UserMessageState.EXPIRED,
    ],
)
def test_a_message_that_has_ended_takes_no_answer_and_keeps_its_first(
    rig: UserMessageRig, state: UserMessageState
) -> None:
    message_id = rig.write()
    rig.end(message_id, state)
    before = rig.stored(message_id)

    result = rig.reply(message_id, text="another answer")

    assert result.rejection is RejectCode.NOT_APPLICABLE
    assert (result.user_message, result.request) == (None, None)
    assert state.value in result.problems[0]
    assert rig.stored(message_id) == before
    assert rejection_rows(rig.store) == [
        (RECIPIENT, "reply", "-", message_id, "-", "not_applicable")
    ]


def test_a_message_past_its_expiry_takes_no_answer(rig: UserMessageRig) -> None:
    message_id = rig.write()
    rig.later(TTL)
    rig.beat(ONE)

    result = rig.reply(message_id, text=ANSWER)

    assert result.rejection is RejectCode.NOT_APPLICABLE
    assert UserMessageState.EXPIRED.value in result.problems[0]
    assert rig.stored(message_id).state is UserMessageState.EXPIRED


@REQUEST_ACTIONS
def test_a_requests_action_on_a_user_message_names_answer(
    rig: UserMessageRig, action: str, fields: dict[str, Any]
) -> None:
    message_id = rig.write()

    result = rig.reply(message_id, action, **fields)

    assert result.rejection is RejectCode.NOT_APPLICABLE
    assert "`answer`" in result.problems[0]
    assert rig.stored(message_id).state is UserMessageState.OPEN


@pytest.mark.parametrize("state", list(RequestState))
def test_answer_on_a_request_names_the_other_actions(
    rig: UserMessageRig, tmp_path: Path, state: RequestState
) -> None:
    sender = message_deps(tmp_path, rig.clock)
    send_request_as_sender(rig.store, sender, "ask")
    if state is RequestState.ACCEPTED:
        rig.reply("ask", "accept")
    elif state is not RequestState.OPEN:
        end_request(rig.store, "ask", state, sender)

    result = rig.reply("ask", text=ANSWER)

    assert result.rejection is RejectCode.NOT_APPLICABLE
    assert "accept, decline, done" in result.problems[0]
    with rig.store.read() as transaction:
        request = get_message(transaction, "ask")
    assert request is not None
    assert (request.state, request.result) == (state, None)


@pytest.mark.parametrize(
    "session_id", [None, TWO, "3" * 32], ids=["none", "another", "not-ticked"]
)
def test_only_the_session_written_to_may_answer(
    rig: UserMessageRig, session_id: str | None
) -> None:
    message_id = rig.write()
    before = rig.stored(message_id)

    result = rig.reply(message_id, session_id=session_id, text="mine")

    assert result.rejection is RejectCode.NOT_ADDRESSEE
    assert "`reply` tool" in result.problems[0]
    assert rig.stored(message_id) == before
    assert rejection_rows(rig.store) == [
        (RECIPIENT, "reply", "-", message_id, "-", "not_addressee")
    ]


def test_the_same_session_id_from_another_machine_may_not_answer(
    rig: UserMessageRig,
) -> None:
    message_id = rig.write()
    before = rig.stored(message_id)
    rig.as_another_machine()

    result = rig.reply(message_id, text="mine")

    assert result.rejection is RejectCode.NOT_ADDRESSEE
    assert rig.stored(message_id) == before


def test_another_session_is_not_told_the_state(rig: UserMessageRig) -> None:
    message_id = rig.write()
    rig.end(message_id, UserMessageState.CANCELLED)

    result = rig.reply(message_id, session_id=TWO, text="mine")

    assert result.rejection is RejectCode.NOT_ADDRESSEE
    assert UserMessageState.CANCELLED.value not in result.problems[0]


def test_an_id_no_message_has_is_unknown(rig: UserMessageRig) -> None:
    result = rig.reply("user:99", text=ANSWER)

    assert result.rejection is RejectCode.UNKNOWN_REQUEST
    assert "user:99" in result.problems[0]


@pytest.mark.parametrize("bad_id", ["user:", "user:0", "user:x", "other:1"])
def test_an_id_of_neither_form_is_one_problem(rig: UserMessageRig, bad_id: str) -> None:
    result = rig.reply(bad_id, text=ANSWER)

    assert result.rejection is RejectCode.MALFORMED
    assert len(result.problems) == 1


def test_cancel_of_a_user_message_is_malformed(rig: UserMessageRig) -> None:
    message_id = rig.write()

    result = cancel(
        rig.store, CONFIG, {"id": message_id}, directory=DIRECTORY, deps=rig.deps
    )

    assert result.rejection is RejectCode.MALFORMED
    assert rig.stored(message_id).state is UserMessageState.OPEN


@pytest.mark.parametrize("field", ["id", "parent"])
def test_send_cannot_name_a_user_message(
    rig: UserMessageRig, tmp_path: Path, field: str
) -> None:
    message_id = rig.write()
    document = {
        "id": "ask",
        "to": RECIPIENT_NAME,
        "subject": "s",
        "body": "b",
        field: message_id,
    }

    result = send(
        rig.store,
        CONFIG,
        document,
        directory=DIRECTORY,
        deps=message_deps(tmp_path, rig.clock),
    )

    assert result.rejection is RejectCode.MALFORMED


def test_an_answer_at_the_limit_is_stored_whole(rig: UserMessageRig) -> None:
    message_id = rig.write()
    text = "x" * MAX_RESULT_LENGTH

    assert rig.reply(message_id, text=text).outcome is ReplyOutcome.APPLIED
    assert rig.stored(message_id).answer == text


@pytest.mark.parametrize(
    "fields",
    [
        {},
        {"text": " \n"},
        {"text": "x" * (MAX_RESULT_LENGTH + 1)},
        {"text": ANSWER, "commit": "a" * 40},
        {"text": ANSWER, "version": "v1.0.0"},
    ],
    ids=["none", "blank", "too-long", "commit", "version"],
)
def test_an_answer_of_another_shape_is_malformed(
    rig: UserMessageRig, fields: dict[str, Any]
) -> None:
    message_id = rig.write()

    result = rig.reply(message_id, **fields)

    assert result.rejection is RejectCode.MALFORMED
    assert rig.stored(message_id).state is UserMessageState.OPEN
