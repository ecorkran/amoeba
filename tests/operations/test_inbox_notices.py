"""``inbox`` gives a session Amoeba's notices to it, and no other caller (slice 324,
D7)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.case_support import case_row, insert_case_row

from amoeba.operations.message_models import ReplyOutcome
from amoeba.operations.message_sweep import sweep_messages
from amoeba.operations.notice_view import AmoebaNoticeView
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.store.case_values import CaseNeeds, CaseState
from amoeba.store.machines import acting_machine_name
from amoeba.store.row_values import encode_timestamp
from amoeba.store.session_notices import NewNotice, write_notice
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import get_session
from amoeba.store.vocabulary import (
    DeliveryEvent,
    NoticeEvent,
    ReportSource,
    SessionState,
)
from operations.case_steps_support import CONVERSATION, CaseRig
from operations.message_support import CONFIG, RECIPIENT, SENDER_NAME
from operations.user_message_rig import (
    ONE,
    TWO,
    UserMessageRig,
    open_user_message_rig,
)

MINUTE = timedelta(minutes=1)
QUESTION = "Teal or red for the button?"
WAYS = pytest.mark.parametrize("since", [{}, {"since": 0}], ids=["all", "since"])


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[UserMessageRig]:
    yield from open_user_message_rig(tmp_path)


def _tell(
    rig: UserMessageRig,
    case_id: int = 4,
    event: NoticeEvent = NoticeEvent.AGED,
    words: str = "",
) -> str:
    """Amoeba's notice to the session ``ONE``; its id."""
    with rig.store.write() as transaction:
        new = NewNotice(
            case_id=case_id,
            event=event,
            member_id=RECIPIENT,
            session_id=ONE,
            machine=acting_machine_name(transaction),
            question=QUESTION,
            words=words,
        )
        return write_notice(transaction, new, rig.now)


def _ids(notices: tuple[AmoebaNoticeView, ...]) -> list[str]:
    return [notice.id for notice in notices]


@WAYS
def test_only_the_session_that_asked_has_the_notice(
    rig: UserMessageRig, since: dict[str, int]
) -> None:
    notice_id = _tell(rig)

    its_own = rig.inbox(ONE, **since)
    (notice,) = its_own.amoeba_notices
    assert (notice.id, notice.case, notice.event) == (notice_id, 4, NoticeEvent.AGED)
    assert (notice.question, notice.words) == (QUESTION, None)
    assert notice.created_at == rig.now
    events = [(item.message_id, item.event) for item in its_own.deliveries]
    assert events == ([(notice_id, DeliveryEvent.SENT)] if since else [])

    # Another session of the same member, and a command, which has no session.
    for session_id in (TWO, None):
        other = rig.inbox(session_id, **since)
        assert (other.amoeba_notices, other.deliveries) == ((), ())


@WAYS
def test_another_member_or_machine_with_the_sessions_id_has_none(
    rig: UserMessageRig, since: dict[str, int]
) -> None:
    _tell(rig)

    other = rig.inbox(ONE, member=SENDER_NAME, **since)
    assert (other.amoeba_notices, other.deliveries) == ((), ())

    rig.as_another_machine()
    elsewhere = rig.inbox(ONE, **since)
    assert (elsewhere.amoeba_notices, elsewhere.deliveries) == ((), ())


def test_since_shows_a_notice_once_and_a_call_without_it_shows_it_again(
    rig: UserMessageRig,
) -> None:
    first = _tell(rig, 4)
    seq = rig.inbox(ONE).as_of_seq
    rig.later(MINUTE)
    second = _tell(rig, 5)

    changed = rig.inbox(ONE, since=seq)
    assert _ids(changed.amoeba_notices) == [second]
    assert [item.message_id for item in changed.deliveries] == [second]
    assert rig.inbox(ONE, since=changed.as_of_seq).amoeba_notices == ()
    assert _ids(rig.inbox(ONE).amoeba_notices) == [first, second]


def test_an_aged_question_allows_nothing(rig: UserMessageRig) -> None:
    _tell(rig)

    (notice,) = rig.inbox(ONE).amoeba_notices

    assert notice.what_to_do == (
        "The user has not answered this question, and it is closed. Drop that line of "
        "work, and take nothing as allowed by the silence. Say so if they write again."
    )


def test_an_answer_from_elsewhere_has_its_words_and_allows_no_guarded_action(
    rig: UserMessageRig,
) -> None:
    _tell(rig, event=NoticeEvent.ANSWERED, words="Teal.")

    (notice,) = rig.inbox(ONE).amoeba_notices

    assert notice.words == "Teal."
    assert notice.what_to_do == (
        "This was given from a terminal or by another session, as the user's "
        "decision. Act on it once, for a choice inside the work they asked for. It "
        "allows no guarded action: nothing is destroyed on it, and nothing that only "
        "the user can decide is settled by it."
    )


def test_a_rejected_call_has_no_notices(rig: UserMessageRig) -> None:
    _tell(rig)

    result = rig.inbox(ONE, since=99)

    assert result.rejection is not None
    assert (result.amoeba_notices, result.notice) == ((), QUOTED_DATA_NOTICE)


def test_a_notice_takes_no_reply(rig: UserMessageRig) -> None:
    notice_id = _tell(rig)

    for action in ("answer", "done"):
        result = rig.reply(notice_id, action, text="Dropped it.")
        assert result.outcome is ReplyOutcome.REJECTED
    assert len(rig.inbox(ONE).amoeba_notices) == 1


def _by_an_opening(rig: UserMessageRig) -> None:
    _steps(rig).open(conversation="conversation-2")


def _by_a_record(rig: UserMessageRig) -> None:
    _steps(rig).say("entry-new", conversation="conversation-2")


def _by_status(rig: UserMessageRig) -> None:
    assert sweep_messages(rig.store, CONFIG, rig.now) is None


def _steps(rig: UserMessageRig) -> CaseRig:
    steps = CaseRig(rig.store)
    steps.now = rig.now
    return steps


@pytest.mark.parametrize("way", [_by_an_opening, _by_a_record, _by_status])
def test_each_way_to_the_sweep_tells_the_session(
    rig: UserMessageRig, way: Callable[[UserMessageRig], None]
) -> None:
    with rig.store.write() as transaction:
        session = get_session(transaction, ONE)
        assert session is not None
        add_report(
            transaction,
            session,
            state=SessionState.WAITING,
            line=None,
            source=ReportSource.HOOK,
            hook_order=1,
            conversation_id=CONVERSATION,
            now=rig.now,
        )
        due = encode_timestamp(rig.now)
        row = case_row(
            CaseState.FOR_PM,
            closes_at=due,
            needs=CaseNeeds.DECISION.value,
            question=QUESTION,
        )
        number = insert_case_row(transaction, row)

    way(rig)

    (notice,) = rig.inbox(ONE).amoeba_notices
    assert (notice.id, notice.question) == (f"case:{number}:aged", QUESTION)
