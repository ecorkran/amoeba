"""The sessions that a case stands for in ``needs_you``, while it waits on the user and
after it has ended (slice 324, D2)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.question_support import MEMBER_ID, NOW
from store.user_message_support import end_message, write_message

from amoeba.operations.needs_you_models import (
    NeedsYouCase,
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouPart,
    Stalls,
)
from amoeba.operations.user_message_models import Writing
from amoeba.store.case_ends import close_answered, close_cases, close_dismissed
from amoeba.store.case_values import CaseNeeds, CaseState
from amoeba.store.said import get_said
from amoeba.store.session_notices import NewNotice, write_notice
from amoeba.store.sessions import delete_session
from amoeba.store.vocabulary import (
    Door,
    NoticeEvent,
    SessionState,
    UserMessageState,
)
from operations.needs_you_rig import (
    ASKED,
    CASE_WAITS,
    CONVERSATION,
    SESSION,
    asks,
    entries_in,
    session_says,
    session_waits,
)
from operations.work_support import Rig, open_rig

OTHER = "b" * 32
MINUTE = timedelta(minutes=1)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        yield opened


def _the_case(rig: Rig) -> tuple[NeedsYouEntry, NeedsYouCase]:
    (entry,) = entries_in(rig)
    assert entry.kind is NeedsYouKind.CASE and entry.case is not None
    return entry, entry.case


def _the_session(rig: Rig) -> NeedsYouEntry:
    (entry,) = entries_in(rig)
    assert entry.kind is NeedsYouKind.SESSION and entry.case is None
    assert entry.session is not None and entry.session.session_id == SESSION
    return entry


# --- which session a case stands for --------------------------------------------


def test_after_clear_the_old_case_has_no_session_and_the_window_is_listed(
    rig: Rig,
) -> None:
    asks(rig)
    session_waits(rig)
    session_waits(rig, "conversation-2")

    # The one that stands still is first.
    session, case = entries_in(rig)

    assert case.case is not None
    assert (case.case.session, case.case.writing) == (None, Writing.ENDED)
    assert case.stalls is Stalls.NONE
    assert (session.kind, session.part) == (NeedsYouKind.SESSION, NeedsYouPart.DECIDE)


def test_of_two_sessions_in_one_conversation_the_newer_has_its_case(rig: Rig) -> None:
    asks(rig)
    session_says(rig, OTHER, SessionState.WAITING, conversation=CONVERSATION)
    session_waits(rig)

    by_kind = {entry.kind: entry for entry in entries_in(rig)}

    case, older = by_kind[NeedsYouKind.CASE].case, by_kind[NeedsYouKind.SESSION].session
    assert case is not None and case.session is not None and older is not None
    assert (case.session.session_id, older.session_id) == (SESSION, OTHER)


def test_a_session_whose_client_has_no_hook_is_listed(rig: Rig) -> None:
    asks(rig)
    session_waits(rig, conversation=None)

    assert {entry.kind for entry in entries_in(rig)} == {
        NeedsYouKind.CASE,
        NeedsYouKind.SESSION,
    }


def test_a_session_whose_case_is_settled_or_judged_is_listed(rig: Rig) -> None:
    asks(rig, state=CaseState.SETTLED)
    later = "2026-11-10T12:05:00Z"
    asks(rig, state=CaseState.JUDGING, judge_by=later)
    session_waits(rig)

    assert _the_session(rig).part is NeedsYouPart.DECIDE


# --- cases that ended while the session waits -----------------------------------


def test_a_case_past_its_time_and_its_session_go_together(rig: Rig) -> None:
    asks(rig, needs=CaseNeeds.DECISION.value)
    rig.advance(CASE_WAITS - MINUTE)
    session_waits(rig)
    _the_case(rig)

    rig.now = NOW + CASE_WAITS
    session_waits(rig)

    # No sweep has recorded it.
    assert entries_in(rig) == ()


def test_a_session_that_asked_nothing_is_last_even_when_its_case_aged(
    rig: Rig,
) -> None:
    asks(rig, needs=CaseNeeds.NOTHING.value)
    session_waits(rig)
    waits = _the_session(rig)
    assert (waits.part, waits.stalls) == (NeedsYouPart.NO_QUESTION, Stalls.SESSION)

    rig.now = NOW + CASE_WAITS
    session_waits(rig)

    assert _the_session(rig).part is NeedsYouPart.DECIDE


@pytest.mark.parametrize("door", list(Door))
def test_only_a_dismissal_on_the_page_hides_the_session(rig: Rig, door: Door) -> None:
    number = asks(rig)
    session_waits(rig)
    rig.advance(MINUTE)
    with rig.store.write() as transaction:
        assert close_dismissed(transaction, number, None, door=door, now=rig.now)

    if door is not Door.PAGE:
        _the_session(rig)
        return
    assert entries_in(rig) == ()

    # Prompted, it works and waits again, with no case this time.
    rig.advance(MINUTE)
    session_says(rig, SESSION, SessionState.WORKING, conversation=CONVERSATION)
    session_waits(rig)
    _the_session(rig)


def _answer(rig: Rig, number: int, message_id: str | None, door: Door) -> None:
    said = None if message_id is None else int(message_id.removeprefix("user:"))
    with rig.store.write() as transaction:
        assert close_answered(
            transaction,
            number,
            "Friday",
            said=said if door is Door.PAGE else None,
            door=door,
            took=False,
            now=rig.now,
        )


def _message(rig: Rig, session_id: str = SESSION) -> str:
    with rig.store.write() as transaction:
        return write_message(
            transaction, session_id=session_id, member_id=MEMBER_ID, now=rig.now
        )


@pytest.mark.parametrize(
    ("state", "hidden"),
    [
        (None, True),
        (UserMessageState.ANSWERED, True),
        # He took it back before the agent read it: the window still waits on him.
        (UserMessageState.CANCELLED, False),
    ],
)
def test_an_answer_hides_the_session_that_has_the_message(
    rig: Rig, state: UserMessageState | None, hidden: bool
) -> None:
    number = asks(rig)
    session_waits(rig)
    rig.advance(MINUTE)
    message = _message(rig)
    _answer(rig, number, message, Door.PAGE)
    if state is not None:
        with rig.store.write() as transaction:
            end_message(transaction, message, state, rig.now)

    if hidden:
        assert entries_in(rig) == ()
    else:
        _the_session(rig)


def test_an_answer_that_ran_out_unread_brings_the_session_back(rig: Rig) -> None:
    number = asks(rig)
    session_waits(rig)
    rig.advance(MINUTE)
    _answer(rig, number, _message(rig), Door.PAGE)
    assert entries_in(rig) == ()

    rig.advance(timedelta(days=30))
    # Its heartbeat goes on; its last report does not change.
    with rig.store.write() as transaction:
        transaction.execute(
            "UPDATE sessions SET heartbeat_at = ?", (rig.now.isoformat(),)
        )

    _the_session(rig)


def test_an_answer_that_told_nobody_hides_nothing(rig: Rig) -> None:
    """The laptop slept: its session was not live when he answered, and it wakes."""
    number = asks(rig)
    session_waits(rig)
    rig.advance(MINUTE)
    _answer(rig, number, _message(rig, OTHER), Door.PAGE)

    kinds = [entry.kind for entry in entries_in(rig)]

    assert NeedsYouKind.SESSION in kinds


@pytest.mark.parametrize("noticed", [True, False])
def test_an_answer_from_a_terminal_hides_a_session_with_its_notice(
    rig: Rig, noticed: bool
) -> None:
    number = asks(rig)
    session_waits(rig)
    rig.advance(MINUTE)
    _answer(rig, number, None, Door.CLI)
    if noticed:
        notice = NewNotice(
            case_id=number,
            event=NoticeEvent.ANSWERED,
            member_id=MEMBER_ID,
            session_id=SESSION,
            machine="local",
            question=ASKED,
            words="Friday",
        )
        with rig.store.write() as transaction:
            write_notice(transaction, notice, rig.now)

    assert bool(entries_in(rig)) is not noticed


@pytest.mark.parametrize(("door", "hidden"), [(Door.PAGE, True), (None, False)])
def test_a_message_from_the_page_hides_the_session_and_typed_words_do_not(
    rig: Rig, door: Door | None, hidden: bool
) -> None:
    asks(rig)
    session_waits(rig)
    rig.advance(MINUTE)
    said = int(_message(rig).removeprefix("user:"))
    with rig.store.write() as transaction:
        record = get_said(transaction, said, rig.now)
        assert record is not None
        close_cases(transaction, record, CONVERSATION, rig.now, door=door)

    assert (entries_in(rig) == ()) is hidden


def test_a_case_that_still_asks_hides_the_session_whatever_else_ended(
    rig: Rig,
) -> None:
    first, _ = asks(rig), asks(rig)
    session_waits(rig)
    rig.advance(MINUTE)
    with rig.store.write() as transaction:
        assert close_dismissed(transaction, first, None, door=Door.MCP, now=rig.now)

    _the_case(rig)


def test_the_case_of_a_session_that_ended_stays(rig: Rig) -> None:
    asks(rig)
    session_waits(rig)
    with rig.store.write() as transaction:
        delete_session(transaction, SESSION)

    entry, case = _the_case(rig)

    assert (entry.stalls, case.writing) == (Stalls.NONE, Writing.ENDED)
