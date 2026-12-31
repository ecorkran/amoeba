"""The user's messages on a session's page, and when the session sees one (386, D8)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.table_rows import all_rows

from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.said_models import SAID_NOTICE
from amoeba.operations.session_models import (
    SESSION_LIST_LIMIT,
    EndedSession,
    SessionOutcome,
    SessionRejection,
    SessionResult,
)
from amoeba.operations.session_view import session
from amoeba.operations.user_message_models import Writing
from amoeba.store.vocabulary import UserMessageState
from amoeba.wire.times import DOOR_VERSION
from operations.message_support import CONFIG, RECIPIENT, RECIPIENT_NAME
from operations.session_page_rig import report
from operations.user_message_rig import (
    ONE,
    STALE,
    TTL,
    TWO,
    UserMessageRig,
    open_user_message_rig,
)

ONE_SECOND = timedelta(seconds=1)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[UserMessageRig]:
    yield from open_user_message_rig(tmp_path)


def _page(rig: UserMessageRig, asked: str = ONE) -> SessionResult:
    return session(rig.store, {"session": asked}, CONFIG, lambda: rig.now, DOOR_VERSION)


# --- when it is seen ----------------------------------------------------------------


def test_a_session_without_push_sees_it_when_it_checks(rig: UserMessageRig) -> None:
    assert _page(rig).writing is Writing.WHEN_IT_CHECKS


def test_a_session_with_push_confirmed_is_told_at_once(rig: UserMessageRig) -> None:
    rig.beat(ONE, push_confirmed_at=rig.now)

    assert _page(rig).writing is Writing.TOLD_AT_ONCE


@pytest.mark.parametrize("version", [DOOR_VERSION - 1, DOOR_VERSION + 1])
def test_a_session_on_another_door_version_is_behind_whatever_its_push(
    rig: UserMessageRig, version: int
) -> None:
    rig.beat(ONE, push_confirmed_at=rig.now, door_version=version)

    assert _page(rig).writing is Writing.BEHIND


# --- the messages -------------------------------------------------------------------


def test_each_session_has_its_own_messages_newest_first(rig: UserMessageRig) -> None:
    first = rig.sent("first").id
    rig.later(ONE_SECOND)
    second = rig.sent("second").id
    rig.sent("for the other", session_id=TWO)

    result = _page(rig)

    assert [each.id for each in result.messages] == [second, first]
    assert result.messages_more is False
    assert result.words == ()
    assert [each.text for each in _page(rig, TWO).messages] == ["for the other"]


@pytest.mark.parametrize("extra", [0, 1])
def test_more_than_the_limit_are_cut_and_said_so(
    rig: UserMessageRig, extra: int
) -> None:
    for number in range(SESSION_LIST_LIMIT + extra):
        rig.write(f"message {number}")

    result = _page(rig)

    assert len(result.messages) == SESSION_LIST_LIMIT
    assert result.messages_more is bool(extra)
    assert result.messages[0].text == f"message {SESSION_LIST_LIMIT + extra - 1}"


def test_the_notices_say_whose_the_texts_are(rig: UserMessageRig) -> None:
    empty = _page(rig)
    rig.sent("Friday")
    of_the_user = _page(rig)
    rig.sent("Friday", question="Now or Friday?")
    with_a_question = _page(rig)

    assert (empty.notice, empty.said_notice) == (None, None)
    assert (of_the_user.notice, of_the_user.said_notice) == (None, SAID_NOTICE)
    assert with_a_question.notice == QUOTED_DATA_NOTICE


def test_one_past_its_expiry_reads_as_expired_with_nothing_written(
    rig: UserMessageRig,
) -> None:
    rig.sent()
    rig.later(TTL)
    rig.beat(ONE)
    before = all_rows(rig.store)

    (message,) = _page(rig).messages

    assert message.state is UserMessageState.EXPIRED
    assert all_rows(rig.store) == before


# --- a session that has ended --------------------------------------------------------


def test_a_session_that_went_stale_unreported_is_ended_with_its_messages(
    rig: UserMessageRig,
) -> None:
    sent = rig.sent()
    rig.later(STALE + ONE_SECOND)
    before = all_rows(rig.store)

    result = _page(rig)

    assert result.outcome is SessionOutcome.ENDED
    assert result.session is None
    assert result.ended == EndedSession(
        session_id=ONE,
        member_id=RECIPIENT,
        member_name=RECIPIENT_NAME,
        machine=sent.machine,
        last_reported_at=None,
    )
    assert result.writing is None
    assert [each.state for each in result.messages] == [UserMessageState.UNDELIVERED]
    assert all_rows(rig.store) == before


def test_an_ended_session_that_reported_has_both(rig: UserMessageRig) -> None:
    report(
        rig.store, "Before the sleep", session_id=ONE, member_id=RECIPIENT, now=rig.now
    )
    reported_at = rig.now
    rig.later(ONE_SECOND)
    sent = rig.sent()
    rig.later(STALE + ONE_SECOND)

    result = _page(rig)

    assert result.ended is not None
    assert result.ended.last_reported_at == reported_at
    assert len(result.reports) == 1
    assert [each.id for each in result.messages] == [sent.id]


def test_with_no_report_and_no_message_it_is_still_no_such_session(
    rig: UserMessageRig,
) -> None:
    rig.sent()
    rig.later(STALE + ONE_SECOND)

    assert _page(rig, TWO).rejection is SessionRejection.NO_SUCH_SESSION
    # A short id names a running session only, whatever is kept of an ended one.
    assert _page(rig, ONE[:8]).rejection is SessionRejection.NO_SUCH_SESSION
