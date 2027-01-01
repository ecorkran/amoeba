"""``inbox`` gives a session what the user wrote to it, and no other caller (slice 386,
D3, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

import pytest
from store.message_support import count

from amoeba.operations.names import OperationName
from amoeba.operations.page_calls import GIVE_MANDATE
from amoeba.operations.user_message_models import USER_NOTICE
from amoeba.store.vocabulary import DeliveryEvent, UserMessageState
from operations.message_support import (
    SENDER,
    SENDER_NAME,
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

MINUTE = timedelta(minutes=1)
UNREAD = {"since": 0}
WAYS = pytest.mark.parametrize("since", [{}, UNREAD], ids=["all", "since"])


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[UserMessageRig]:
    yield from open_user_message_rig(tmp_path)


@WAYS
def test_only_the_session_written_to_has_the_message(
    rig: UserMessageRig, since: dict[str, int]
) -> None:
    message_id = rig.write(" Friday\n", question="now or Friday?")

    its_own = rig.inbox(ONE, **since)
    (message,) = its_own.user_messages
    assert (message.id, message.said) == (message_id, 1)
    assert (message.text, message.question) == (" Friday\n", "now or Friday?")
    assert message.state is UserMessageState.OPEN
    assert its_own.user_notice == USER_NOTICE
    events = [(item.message_id, item.event) for item in its_own.deliveries]
    assert events == ([(message_id, DeliveryEvent.SENT)] if since else [])

    for session_id in (TWO, None):
        other = rig.inbox(session_id, **since)
        assert (other.user_messages, other.user_notice) == ((), None)
        assert other.deliveries == ()


@WAYS
def test_another_repos_inbox_has_that_repos_mail_and_none_of_the_users(
    rig: UserMessageRig, since: dict[str, int], tmp_path: Path
) -> None:
    rig.write()
    sender = message_deps(tmp_path, rig.clock)
    send_request_as_sender(rig.store, sender, "ask")

    result = rig.inbox(ONE, member=SENDER_NAME, **since)

    assert result.member == SENDER
    assert [view.id for view in result.requests] == ([] if since else ["ask"])
    assert (result.user_messages, result.user_notice) == ((), None)


@WAYS
def test_a_session_that_has_not_ticked_has_none(
    rig: UserMessageRig, since: dict[str, int]
) -> None:
    rig.write()

    assert rig.inbox("3" * 32, **since).user_messages == ()


@WAYS
def test_the_same_session_id_from_another_machine_has_none(
    rig: UserMessageRig, since: dict[str, int]
) -> None:
    rig.write()
    rig.as_another_machine()

    result = rig.inbox(ONE, **since)

    assert (result.user_messages, result.deliveries) == ((), ())


@WAYS
def test_past_its_expiry_it_reads_as_expired_with_nothing_written(
    rig: UserMessageRig, since: dict[str, int]
) -> None:
    message_id = rig.write()
    seq = rig.inbox(ONE).as_of_seq
    rig.later(TTL)
    rig.beat(ONE)

    asked = {} if not since else {"since": seq}
    (message,) = rig.inbox(ONE, **asked).user_messages

    assert message.state is UserMessageState.EXPIRED
    assert message.state_changed_at == message.expires_at == rig.now
    assert rig.stored(message_id).state is UserMessageState.OPEN
    with rig.store.read() as transaction:
        assert count(transaction, "deliveries") == 1


def test_an_answered_message_stays_without_since_with_its_answer(
    rig: UserMessageRig,
) -> None:
    message_id = rig.write()
    rig.later(MINUTE)
    rig.end(message_id, UserMessageState.ANSWERED)

    result = rig.inbox(ONE)

    (message,) = result.user_messages
    assert (message.state, message.reply) == (UserMessageState.ANSWERED, "Will do.")
    assert message.state_changed_at == rig.now
    assert rig.inbox(ONE, since=result.as_of_seq).user_messages == ()


def test_messages_are_oldest_first_and_since_leaves_out_the_unchanged(
    rig: UserMessageRig,
) -> None:
    first = rig.write("first")
    seq = rig.inbox(ONE).as_of_seq
    rig.later(MINUTE)
    second = rig.write("second")

    assert [each.id for each in rig.inbox(ONE).user_messages] == [first, second]
    changed = rig.inbox(ONE, since=seq)
    assert [each.id for each in changed.user_messages] == [second]
    assert [item.message_id for item in changed.deliveries] == [second]


def test_a_session_whose_row_went_stale_reads_its_message_as_undelivered(
    rig: UserMessageRig,
) -> None:
    beat_at = rig.now
    rig.write()
    rig.later(STALE)

    (message,) = rig.inbox(ONE).user_messages

    assert message.state is UserMessageState.UNDELIVERED
    assert message.state_changed_at == beat_at


def test_with_no_message_there_is_no_notice_of_the_user(rig: UserMessageRig) -> None:
    result = rig.inbox(ONE)

    assert (result.user_messages, result.user_notice) == ((), None)


def test_a_message_that_gave_a_mandate_names_it_also_once_it_has_ended(
    rig: UserMessageRig,
) -> None:
    rig.reports_from("conversation-1")
    plain = rig.sent("Friday")
    rig.later(MINUTE)
    picked = {"session": ONE, "initiative": 320, "order": "slices", "key": str(uuid4())}
    given = rig.on_page(GIVE_MANDATE, picked).message

    def named() -> dict[str, int | None]:
        return {each.id: each.mandate for each in rig.inbox(ONE).user_messages}

    assert named() == {plain.id: None, given.id: 1}

    rig.on_page(OperationName.CARRY_STOP, {"mandate": 1})

    assert named() == {plain.id: None, given.id: 1}
