"""The cases that wait on the user as entries of ``needs_you``, and the sessions they
stand for (slice 324, D1, D2)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.case_support import look_up
from store.question_support import MEMBER_ID, NOW, OTHER_MEMBER_ID
from store.user_message_support import end_message, write_message

from amoeba.operations.needs_you_models import (
    LookedAtView,
    NeedsYouCase,
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouPart,
    NeedsYouSession,
    Stalls,
)
from amoeba.operations.status_needs_you import read_scoped_needs
from amoeba.operations.user_message_models import Writing
from amoeba.store.case_ends import close_answered, close_cases, close_dismissed
from amoeba.store.case_look_ups import encode_look_ups
from amoeba.store.case_values import (
    NOT_JUDGED_REASONS,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.programs import remove_member
from amoeba.store.said import get_said
from amoeba.store.session_notices import NewNotice, write_notice
from amoeba.store.sessions import delete_session
from amoeba.store.vocabulary import (
    Door,
    NoticeEvent,
    SessionState,
    UserMessageState,
)
from amoeba.wire.times import DOOR_VERSION
from operations.needs_you_rig import (
    ASKED,
    CASE_WAITS,
    CONVERSATION,
    DIRECTORY,
    asks,
    entries_in,
    session_says,
)
from operations.work_support import CONFIG, Rig, open_rig

SESSION = "a" * 32
OTHER = "b" * 32
QUESTION = "Should the page keep the old layout?"
RECOMMENDED = "Use the new layout."
WHY = "The layout is a matter of taste."
#: In the answer of a look-up, and in nothing else.
MARKED = "MARKED-ANSWER"
MINUTE = timedelta(minutes=1)


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        yield opened


def _waits(rig: Rig, conversation: str | None = CONVERSATION) -> None:
    """The session waits, having asked in the conversation."""
    session_says(
        rig, SESSION, SessionState.WAITING, "Say the word.", conversation=conversation
    )


def _the_case(rig: Rig) -> tuple[NeedsYouEntry, NeedsYouCase]:
    (entry,) = entries_in(rig)
    assert entry.kind is NeedsYouKind.CASE and entry.case is not None
    return entry, entry.case


def _the_session(rig: Rig) -> NeedsYouEntry:
    (entry,) = entries_in(rig)
    assert entry.kind is NeedsYouKind.SESSION and entry.case is None
    assert entry.session is not None and entry.session.session_id == SESSION
    return entry


# --- what an entry says ---------------------------------------------------------


def test_a_case_says_what_is_asked_and_what_amoeba_makes_of_it(rig: Rig) -> None:
    found = look_up(1).model_copy(update={"answer": MARKED})
    number = asks(
        rig,
        needs=CaseNeeds.DECISION.value,
        question=QUESTION,
        recommendation=RECOMMENDED,
        decision=WHY,
        look_ups=encode_look_ups((found, look_up(2, known=False))),
    )
    _waits(rig)

    entry, case = _the_case(rig)

    assert (entry.part, entry.stalls) == (NeedsYouPart.DECIDE, Stalls.SESSION)
    assert (entry.text, entry.since, entry.machine) == (QUESTION, rig.now, "local")
    assert entry.member is not None and entry.member.id == MEMBER_ID
    assert entry.programs == ("demo",)
    assert entry.commands == (
        f"amoeba answer case:{number} --recommended",
        f'amoeba answer case:{number} --text "<your answer>"',
        f"amoeba dismiss case:{number}",
    )
    assert (entry.run_on, entry.run, entry.session) == (None, None, None)
    assert case == NeedsYouCase(
        case=number,
        reason=CaseReason.LEFT_TO_PM,
        not_judged=False,
        why=WHY,
        recommendation=RECOMMENDED,
        can_take=True,
        looked_at=(
            LookedAtView(name=found.name, known=True, fact=found.fact),
            LookedAtView(name=found.name, known=False, fact=""),
        ),
        writing=Writing.WHEN_IT_CHECKS,
        session=NeedsYouSession(
            session_id=SESSION, client="claude-code", directory=DIRECTORY
        ),
    )
    assert MARKED not in entry.model_dump_json()


def test_a_case_from_before_the_judge_said_what_it_needs(rig: Rig) -> None:
    asks(rig, decision=WHY)

    entry, case = _the_case(rig)

    assert (entry.part, entry.text) == (NeedsYouPart.DECIDE, ASKED)
    assert (case.recommendation, case.can_take, case.why) == (None, False, WHY)


def test_a_declined_decision_is_recommended_beside_the_agents_reason(rig: Rig) -> None:
    said = "The tests fail."
    asks(rig, reason=CaseReason.DECLINED.value, decision="Merge it.", detail=said)

    _, case = _the_case(rig)

    assert (case.recommendation, case.why, case.can_take) == ("Merge it.", said, True)


def test_a_recommendation_too_long_to_take_is_still_shown(rig: Rig) -> None:
    long = "x" * 4_000
    asks(rig, needs=CaseNeeds.DECISION.value, recommendation=long)

    entry, case = _the_case(rig)

    assert (case.recommendation, case.can_take) == (long, False)
    assert not any("--recommended" in command for command in entry.commands)


@pytest.mark.parametrize("reason", sorted(NOT_JUDGED_REASONS))
def test_a_case_that_was_not_judged_says_so(rig: Rig, reason: CaseReason) -> None:
    checked = reason is CaseReason.CHECK_FAILED
    decision = "Merge it." if checked else None
    asks(rig, reason=reason.value, detail="it ran out", decision=decision)

    entry, case = _the_case(rig)

    assert entry.part is NeedsYouPart.DECIDE
    assert (case.reason, case.not_judged) == (reason, True)
    assert (case.recommendation, case.why) == (decision, "it ran out")


def test_a_judgement_that_never_came_back_is_listed_since_its_limit(rig: Rig) -> None:
    limit = rig.now
    asks(rig, state=CaseState.JUDGING)
    assert [entry.since for entry in entries_in(rig)] == [limit]

    rig.advance(MINUTE)

    entry, case = _the_case(rig)
    assert (entry.since, case.reason) == (limit, CaseReason.NO_REPLY)


def test_a_case_of_no_member_and_one_of_a_removed_member_are_listed(rig: Rig) -> None:
    asks(rig, "nobody", member_id=None)
    asks(rig, "removed", member_id=OTHER_MEMBER_ID)
    with rig.store.write() as transaction:
        assert remove_member(transaction, OTHER_MEMBER_ID, rig.now)

    nobody, removed = entries_in(rig)

    assert (nobody.member, nobody.programs) == (None, ())
    assert removed.member is not None and removed.member.id == OTHER_MEMBER_ID
    for entry in (nobody, removed):
        assert entry.case is not None and entry.case.writing is Writing.ENDED


@pytest.mark.parametrize(
    ("version", "pushed", "writing"),
    [
        (DOOR_VERSION, True, Writing.TOLD_AT_ONCE),
        (DOOR_VERSION - 1, True, Writing.BEHIND),
    ],
)
def test_a_case_says_how_its_session_is_reached(
    rig: Rig, version: int, pushed: bool, writing: Writing
) -> None:
    asks(rig)
    session_says(
        rig,
        SESSION,
        SessionState.WORKING,
        conversation=CONVERSATION,
        door_version=version,
        push_confirmed_at=NOW if pushed else None,
    )

    entry, case = _the_case(rig)

    # It works on something else, so nothing stands still.
    assert (case.writing, entry.stalls) == (writing, Stalls.NONE)


def test_status_counts_the_cases_of_other_programs(rig: Rig) -> None:
    asks(rig, "mine")
    asks(rig, "theirs", member_id=OTHER_MEMBER_ID)
    asks(rig, "nobody", member_id=None)

    needs = read_scoped_needs(rig.store, CONFIG, rig.now, DOOR_VERSION, [MEMBER_ID])

    members = {entry.member and entry.member.id for entry in needs.entries}
    assert (members, needs.elsewhere) == ({MEMBER_ID, None}, 1)


# --- which session a case stands for --------------------------------------------


def test_after_clear_the_old_case_has_no_session_and_the_window_is_listed(
    rig: Rig,
) -> None:
    asks(rig)
    _waits(rig)
    _waits(rig, "conversation-2")

    # The one that stands still is first.
    session, case = entries_in(rig)

    assert case.case is not None
    assert (case.case.session, case.case.writing) == (None, Writing.ENDED)
    assert case.stalls is Stalls.NONE
    assert (session.kind, session.part) == (NeedsYouKind.SESSION, NeedsYouPart.DECIDE)


def test_of_two_sessions_in_one_conversation_the_newer_has_its_case(rig: Rig) -> None:
    asks(rig)
    session_says(rig, OTHER, SessionState.WAITING, conversation=CONVERSATION)
    _waits(rig)

    by_kind = {entry.kind: entry for entry in entries_in(rig)}

    case, older = by_kind[NeedsYouKind.CASE].case, by_kind[NeedsYouKind.SESSION].session
    assert case is not None and case.session is not None and older is not None
    assert (case.session.session_id, older.session_id) == (SESSION, OTHER)


def test_a_session_whose_client_has_no_hook_is_listed(rig: Rig) -> None:
    asks(rig)
    _waits(rig, conversation=None)

    assert {entry.kind for entry in entries_in(rig)} == {
        NeedsYouKind.CASE,
        NeedsYouKind.SESSION,
    }


def test_a_session_whose_case_is_settled_or_judged_is_listed(rig: Rig) -> None:
    asks(rig, state=CaseState.SETTLED)
    later = "2026-11-10T12:05:00Z"
    asks(rig, state=CaseState.JUDGING, judge_by=later)
    _waits(rig)

    assert _the_session(rig).part is NeedsYouPart.DECIDE


# --- cases that ended while the session waits -----------------------------------


def test_a_case_past_its_time_and_its_session_go_together(rig: Rig) -> None:
    asks(rig, needs=CaseNeeds.DECISION.value)
    rig.advance(CASE_WAITS - MINUTE)
    _waits(rig)
    _the_case(rig)

    rig.now = NOW + CASE_WAITS
    _waits(rig)

    # No sweep has recorded it.
    assert entries_in(rig) == ()


def test_a_session_that_asked_nothing_is_last_even_when_its_case_aged(
    rig: Rig,
) -> None:
    asks(rig, needs=CaseNeeds.NOTHING.value)
    _waits(rig)
    waits = _the_session(rig)
    assert (waits.part, waits.stalls) == (NeedsYouPart.NO_QUESTION, Stalls.SESSION)

    rig.now = NOW + CASE_WAITS
    _waits(rig)

    assert _the_session(rig).part is NeedsYouPart.DECIDE


@pytest.mark.parametrize("door", list(Door))
def test_only_a_dismissal_on_the_page_hides_the_session(rig: Rig, door: Door) -> None:
    number = asks(rig)
    _waits(rig)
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
    _waits(rig)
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
    _waits(rig)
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
    _waits(rig)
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
    _waits(rig)
    rig.advance(MINUTE)
    _answer(rig, number, _message(rig, OTHER), Door.PAGE)

    kinds = [entry.kind for entry in entries_in(rig)]

    assert NeedsYouKind.SESSION in kinds


@pytest.mark.parametrize("noticed", [True, False])
def test_an_answer_from_a_terminal_hides_a_session_with_its_notice(
    rig: Rig, noticed: bool
) -> None:
    number = asks(rig)
    _waits(rig)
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
    _waits(rig)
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
    _waits(rig)
    rig.advance(MINUTE)
    with rig.store.write() as transaction:
        assert close_dismissed(transaction, first, None, door=Door.MCP, now=rig.now)

    _the_case(rig)


def test_the_case_of_a_session_that_ended_stays(rig: Rig) -> None:
    asks(rig)
    _waits(rig)
    with rig.store.write() as transaction:
        delete_session(transaction, SESSION)

    entry, case = _the_case(rig)

    assert (entry.stalls, case.writing) == (Stalls.NONE, Writing.ENDED)
