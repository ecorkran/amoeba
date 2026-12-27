"""``write_to_session`` with ``replaces``: an undelivered message is sent again (slice
386, D6)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.table_rows import all_rows

from amoeba.operations.message_models import ReplyOutcome
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.user_message_models import WriteToSessionRejection
from amoeba.store.machines import act_as_local, remove_machine
from amoeba.store.said import delete_expired_said, get_said
from amoeba.store.vocabulary import UserMessageState
from operations.message_support import CONFIG, RECIPIENT, SENDER
from operations.user_message_rig import (
    ONE,
    STALE,
    TWO,
    UserMessageRig,
    open_user_message_rig,
)

QUESTION = "now or Friday?"
ON_ANOTHER_MACHINE = "4" * 32


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[UserMessageRig]:
    yield from open_user_message_rig(tmp_path)


@pytest.fixture
def undelivered(rig: UserMessageRig) -> str:
    """A message to ``ONE``, which went stale; ``TWO`` runs. Nothing has swept."""
    message = rig.sent("the second name", question=QUESTION)
    rig.later(STALE)
    rig.beat(TWO)
    return message.id


def test_it_ends_the_old_message_and_keeps_its_question(
    rig: UserMessageRig, undelivered: str
) -> None:
    assert rig.stored(undelivered).state is UserMessageState.OPEN

    again = rig.sent("the second name, please", TWO, replaces=undelivered)

    assert (again.id, again.session_id) == ("user:2", TWO)
    assert (again.text, again.question) == ("the second name, please", QUESTION)
    assert again.state is UserMessageState.OPEN
    old = rig.stored(undelivered)
    assert old.state is UserMessageState.CANCELLED
    assert old.reason == f"sent again as {again.id}"
    assert old.text == "the second name"
    assert rig.deliveries()[1:] == [
        (RECIPIENT, TWO, again.id, "sent"),
        (RECIPIENT, ONE, undelivered, "cancelled"),
    ]
    with rig.store.read() as transaction:
        record = get_said(transaction, again.said, rig.now)
    assert record is not None and record.question == QUESTION


def test_one_recorded_as_undelivered_is_sent_again_too(rig: UserMessageRig) -> None:
    message_id = rig.sent().id
    rig.end(message_id, UserMessageState.UNDELIVERED)

    assert rig.sent("again", TWO, replaces=message_id).id == "user:2"


def test_two_presses_from_two_tabs_send_it_once(
    rig: UserMessageRig, undelivered: str
) -> None:
    rig.sent("again", TWO, replaces=undelivered)
    before = all_rows(rig.store)

    result = rig.send("again", TWO, replaces=undelivered)

    assert result.rejection is WriteToSessionRejection.NOT_UNDELIVERED
    assert UserMessageState.CANCELLED.value in result.problems[0]
    assert all_rows(rig.store) == before


def test_to_a_session_that_has_ended_it_stays_undelivered(
    rig: UserMessageRig, undelivered: str
) -> None:
    before = all_rows(rig.store)

    result = rig.send("again", ONE, replaces=undelivered)

    assert result.rejection is WriteToSessionRejection.NO_SUCH_SESSION
    assert all_rows(rig.store) == before


def test_an_open_message_and_an_unknown_one_are_not_undelivered(
    rig: UserMessageRig,
) -> None:
    open_one = rig.sent().id
    before = all_rows(rig.store)

    for replaces in (open_one, "user:99"):
        result = rig.send("again", TWO, replaces=replaces)
        assert result.rejection is WriteToSessionRejection.NOT_UNDELIVERED

    assert all_rows(rig.store) == before


def test_another_members_session_does_not_get_it(
    rig: UserMessageRig, undelivered: str
) -> None:
    rig.beat("5" * 32, member_id=SENDER)
    before = all_rows(rig.store)

    result = rig.send("again", "5" * 32, replaces=undelivered)

    assert result.rejection is WriteToSessionRejection.OTHER_MEMBER
    assert all_rows(rig.store) == before


def test_the_question_outlives_the_record_of_the_words(rig: UserMessageRig) -> None:
    first = rig.sent(question=QUESTION)
    rig.end(first.id, UserMessageState.UNDELIVERED)
    rig.later(timedelta(days=CONFIG.said_keep_days))
    with rig.store.write() as transaction:
        delete_expired_said(transaction, rig.now)
        assert get_said(transaction, first.said, rig.now) is None
    rig.beat(TWO)

    assert rig.sent("again", TWO, replaces=first.id).question == QUESTION


def test_after_its_machine_is_removed_it_goes_to_another_machines_session(
    rig: UserMessageRig,
) -> None:
    rig.as_another_machine()
    rig.beat(ON_ANOTHER_MACHINE)
    message = rig.sent(session_id=ON_ANOTHER_MACHINE)
    assert message.machine == "desktop"
    act_as_local(rig.store)
    with rig.store.write() as transaction:
        remove_machine(transaction, "desktop", rig.now)
    assert rig.stored(message.id).state is UserMessageState.UNDELIVERED

    again = rig.sent("again", ONE, replaces=message.id)

    assert (again.machine, again.state) == ("local", UserMessageState.OPEN)


def test_a_woken_session_that_answered_first_wins(
    rig: UserMessageRig, undelivered: str
) -> None:
    rig.beat(ONE)
    assert rig.reply(undelivered, text="did it").outcome is ReplyOutcome.APPLIED

    result = rig.send("again", TWO, replaces=undelivered)

    assert result.rejection is WriteToSessionRejection.NOT_UNDELIVERED
    assert UserMessageState.ANSWERED.value in result.problems[0]


def test_a_woken_session_that_answers_after_it_was_sent_on_is_refused(
    rig: UserMessageRig, undelivered: str
) -> None:
    rig.sent("again", TWO, replaces=undelivered)
    rig.beat(ONE)

    result = rig.reply(undelivered, text="did it")

    assert result.rejection is RejectCode.NOT_APPLICABLE
    assert UserMessageState.CANCELLED.value in result.problems[0]
