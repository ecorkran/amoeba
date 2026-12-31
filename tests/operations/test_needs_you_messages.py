"""The user's undelivered messages in ``needs_you`` and ``status`` (slice 386, D6)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.table_rows import all_rows

from amoeba.operations.needs_you import needs_you
from amoeba.operations.needs_you_models import NeedsYouEntry, NeedsYouKind
from amoeba.operations.status_needs_you import read_scoped_needs
from amoeba.store.vocabulary import UserMessageState
from amoeba.wire.times import DOOR_VERSION
from operations.message_support import CONFIG, RECIPIENT, SENDER
from operations.user_message_rig import (
    ONE,
    STALE,
    TTL,
    TWO,
    UserMessageRig,
    open_user_message_rig,
)

ONE_SECOND = timedelta(seconds=1)
_UNDELIVERED = UserMessageState.UNDELIVERED


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[UserMessageRig]:
    yield from open_user_message_rig(tmp_path)


def _entries(rig: UserMessageRig) -> tuple[NeedsYouEntry, ...]:
    return needs_you(rig.store, {}, CONFIG, lambda: rig.now, DOOR_VERSION).entries


def _ids(rig: UserMessageRig) -> list[str]:
    return [each.message.id for each in _entries(rig) if each.message is not None]


def test_a_recorded_one_is_an_entry_with_the_whole_message(rig: UserMessageRig) -> None:
    sent = rig.sent("Friday", question="Now or Friday?")
    rig.later(ONE_SECOND)
    rig.end(sent.id, UserMessageState.UNDELIVERED)
    recorded_at = rig.now
    rig.later(ONE_SECOND)

    (entry,) = _entries(rig)

    assert entry.kind is NeedsYouKind.UNDELIVERED_MESSAGE
    assert entry.since == recorded_at
    assert entry.member == sent.member
    assert entry.programs == ("demo",)
    assert entry.machine == sent.machine
    assert (entry.text, entry.run, entry.session) == (None, None, None)
    assert (entry.commands, entry.run_on) == (("amoeba view",), None)
    assert entry.message is not None
    assert (entry.message.text, entry.message.question) == ("Friday", "Now or Friday?")
    assert entry.message.state is UserMessageState.UNDELIVERED


def test_one_only_read_as_undelivered_waits_since_the_last_heartbeat(
    rig: UserMessageRig,
) -> None:
    last_heartbeat = rig.now
    rig.later(ONE_SECOND)
    sent = rig.sent()
    assert _entries(rig) == ()
    before = all_rows(rig.store)

    rig.later(STALE)

    (entry,) = _entries(rig)
    assert entry.message is not None
    assert entry.message.id == sent.id
    assert entry.since == last_heartbeat
    assert entry.message.state_changed_at == last_heartbeat
    assert all_rows(rig.store) == before
    assert rig.stored(sent.id).state is UserMessageState.OPEN


@pytest.mark.parametrize(
    "state", [state for state in UserMessageState if state is not _UNDELIVERED]
)
def test_a_message_in_another_state_is_no_entry(
    rig: UserMessageRig, state: UserMessageState
) -> None:
    sent = rig.sent()
    if state is not UserMessageState.OPEN:
        rig.end(sent.id, state)

    assert _entries(rig) == ()


def test_one_past_its_expiry_is_an_entry_only_when_its_session_has_ended(
    rig: UserMessageRig,
) -> None:
    sent = rig.sent()
    rig.later(TTL)
    rig.beat(ONE)
    assert _entries(rig) == ()

    rig.later(STALE)

    assert _ids(rig) == [sent.id]


def test_they_are_oldest_first_and_those_of_one_time_as_they_were_sent(
    rig: UserMessageRig,
) -> None:
    first, second, third = (rig.sent(text).id for text in ("a", "b", "c"))
    rig.end(third, UserMessageState.UNDELIVERED)
    rig.later(ONE_SECOND)
    for message_id in (second, first):
        rig.end(message_id, UserMessageState.UNDELIVERED)

    assert _ids(rig) == [third, first, second]


def test_the_entry_goes_when_it_is_sent_again(rig: UserMessageRig) -> None:
    sent = rig.sent()
    rig.end(sent.id, UserMessageState.UNDELIVERED)

    rig.sent(session_id=TWO, replaces=sent.id)

    assert _entries(rig) == ()


def test_the_entry_goes_when_it_is_dropped(rig: UserMessageRig) -> None:
    sent = rig.sent()
    rig.end(sent.id, UserMessageState.UNDELIVERED)

    rig.drop(sent.id)

    assert _entries(rig) == ()


def test_the_entry_goes_when_its_session_comes_back_and_answers(
    rig: UserMessageRig,
) -> None:
    sent = rig.sent()
    rig.end(sent.id, UserMessageState.UNDELIVERED)

    rig.reply(sent.id, text="Done.")

    assert _entries(rig) == ()
    assert rig.stored(sent.id).state is UserMessageState.ANSWERED


def test_status_has_it_in_its_members_scope_and_counts_it_elsewhere(
    rig: UserMessageRig,
) -> None:
    sent = rig.sent()
    rig.end(sent.id, UserMessageState.UNDELIVERED)

    inside = read_scoped_needs(rig.store, CONFIG, rig.now, DOOR_VERSION, [RECIPIENT])
    outside = read_scoped_needs(rig.store, CONFIG, rig.now, DOOR_VERSION, [SENDER])

    assert inside.entries == _entries(rig)
    assert inside.elsewhere == 0
    assert (outside.entries, outside.elsewhere) == ((), 1)
