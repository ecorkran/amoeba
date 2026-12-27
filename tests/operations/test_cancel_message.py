"""``cancel_message``: the user cancels or drops a message of theirs (slice 386)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store.table_rows import all_rows

from amoeba.operations.user_message_models import (
    CancelMessageOutcome,
    CancelMessageRejection,
)
from amoeba.store.vocabulary import DeliveryEvent, UserMessageState
from operations.message_support import (
    RECIPIENT,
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


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[UserMessageRig]:
    yield from open_user_message_rig(tmp_path)


def test_an_open_message_is_cancelled_and_its_session_told(rig: UserMessageRig) -> None:
    message = rig.sent()

    result = rig.drop(message.id)

    assert result.outcome is CancelMessageOutcome.CANCELLED
    assert result.message is not None
    assert result.message.state is UserMessageState.CANCELLED
    assert (result.message.reason, result.message.reply) == (None, None)
    assert rig.stored(message.id).state is UserMessageState.CANCELLED
    assert rig.deliveries()[1:] == [(RECIPIENT, ONE, message.id, "cancelled")]


@pytest.mark.parametrize("is_recorded", [True, False])
def test_an_undelivered_message_is_dropped(
    rig: UserMessageRig, is_recorded: bool
) -> None:
    message = rig.sent()
    if is_recorded:
        rig.end(message.id, UserMessageState.UNDELIVERED)
    else:
        rig.later(STALE)

    assert rig.drop(message.id).outcome is CancelMessageOutcome.CANCELLED
    assert rig.stored(message.id).state is UserMessageState.CANCELLED
    assert rig.deliveries()[1:] == [(RECIPIENT, ONE, message.id, "cancelled")]


@pytest.mark.parametrize(
    "state",
    [
        UserMessageState.ANSWERED,
        UserMessageState.CANCELLED,
        UserMessageState.EXPIRED,
    ],
)
def test_one_that_has_ended_is_not_applicable(
    rig: UserMessageRig, state: UserMessageState
) -> None:
    message = rig.sent()
    rig.end(message.id, state)
    before = all_rows(rig.store)

    result = rig.drop(message.id)

    assert result.rejection is CancelMessageRejection.NOT_APPLICABLE
    assert state.value in result.problems[0]
    assert all_rows(rig.store) == before


def test_one_past_its_expiry_is_not_applicable_before_a_sweep(
    rig: UserMessageRig,
) -> None:
    message = rig.sent()
    rig.later(TTL)
    rig.beat(ONE)
    before = all_rows(rig.store)

    result = rig.drop(message.id)

    assert result.rejection is CancelMessageRejection.NOT_APPLICABLE
    assert UserMessageState.EXPIRED.value in result.problems[0]
    assert all_rows(rig.store) == before


def test_an_id_no_message_has_and_a_requests_are_refused(
    rig: UserMessageRig, tmp_path: Path
) -> None:
    send_request_as_sender(rig.store, message_deps(tmp_path, rig.clock), "ask")
    before = all_rows(rig.store)

    assert rig.drop("user:99").rejection is CancelMessageRejection.NO_SUCH_MESSAGE
    assert rig.drop("ask").rejection is CancelMessageRejection.MALFORMED
    assert all_rows(rig.store) == before


@pytest.mark.parametrize("since", [{}, {"since": 0}], ids=["all", "since"])
def test_the_agent_reads_a_message_it_had_not_seen_as_cancelled(
    rig: UserMessageRig, since: dict[str, int]
) -> None:
    message = rig.sent()
    rig.drop(message.id)

    result = rig.inbox(ONE, **since)

    (read,) = result.user_messages
    assert (read.id, read.state) == (message.id, UserMessageState.CANCELLED)
    if since:
        assert [each.event for each in result.deliveries] == [
            DeliveryEvent.SENT,
            DeliveryEvent.CANCELLED,
        ]
    assert rig.inbox(TWO, **since).user_messages == ()
