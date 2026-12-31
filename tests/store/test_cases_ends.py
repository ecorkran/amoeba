"""How cases move and end: by a step, by the user's words, by time (slice 320, D4 to
D6)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import sql_cases
from amoeba.store.case_ends import (
    CaseName,
    Judgement,
    close_answered,
    close_case,
    close_cases,
    close_dismissed,
    decline_case,
    leave_case,
    settle_case,
)
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.cases import CaseStatus, get_case
from amoeba.store.message_sweep import sweep, sweep_due
from amoeba.store.programs import remove_member
from amoeba.store.said import (
    NewSaid,
    first_said_since,
    get_said,
    record_page_words,
    record_said,
)
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import Door
from store.activity_world import DESKTOP, ONE, build_world, write_on
from store.case_support import (
    CLOSE_AT,
    CONVERSATION,
    JUDGE_UNTIL,
    KEEP_UNTIL,
    OPENED_AT,
    SEEN_ENTRY,
    case_at,
    for_pm_case,
    judging_case,
    stored_cases,
)
from store.sweep_support import TIMES

SOON = OPENED_AT + timedelta(seconds=20)
LATER = SOON + timedelta(minutes=2)
TICK = timedelta(microseconds=1)
DECISION = Judgement("Take the second.")
OTHER_CONVERSATION = "conversation-2"
RETENTION_DAYS = 30


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def _leave(
    transaction: Transaction, name: CaseName, now: datetime, closes_at: datetime
) -> bool:
    return leave_case(
        transaction,
        name,
        DECISION,
        CaseReason.LEFT_TO_PM,
        detail=None,
        now=now,
        closes_at=closes_at,
    )


def _settled(transaction: Transaction, conversation_id: str = CONVERSATION) -> CaseName:
    name = judging_case(transaction, conversation_id)
    assert settle_case(transaction, name, DECISION, SOON)
    return name


def _say(
    transaction: Transaction,
    entry_uuid: str,
    now: datetime,
    conversation_id: str = CONVERSATION,
) -> int:
    new = NewSaid(
        session_id=conversation_id,
        entry_uuid=entry_uuid,
        project_id=None,
        directory="/work/consumer",
        text=f"words of {entry_uuid}",
        text_cut=False,
        question=None,
        question_cut=False,
    )
    return record_said(transaction, new, now=now, expires_at=now + timedelta(days=30))


def _write(transaction: Transaction, entry_uuid: str, now: datetime = LATER) -> int:
    """He writes the entry in ``CONVERSATION``; the record's number."""
    number = _say(transaction, entry_uuid, now)
    record = get_said(transaction, number, now)
    assert record is not None
    close_cases(transaction, record, CONVERSATION, LATER, door=None)
    return number


# --- settling and leaving ----------------------------------------------------


def test_a_second_judgement_changes_nothing(store: Store) -> None:
    with store.write() as transaction:
        name = _settled(transaction)
    before = stored_cases(store)

    with store.write() as transaction:
        assert not settle_case(transaction, name, Judgement("Other."), LATER)
        assert not _leave(transaction, name, LATER, CLOSE_AT)

    assert stored_cases(store) == before


def test_a_judgement_at_its_limit_is_too_late(store: Store) -> None:
    with store.write() as transaction:
        name = judging_case(transaction)
    before = stored_cases(store)

    with store.write() as transaction:
        assert not settle_case(transaction, name, DECISION, JUDGE_UNTIL)
        assert not _leave(transaction, name, JUDGE_UNTIL, CLOSE_AT)
    assert stored_cases(store) == before

    with store.write() as transaction:
        assert settle_case(transaction, name, DECISION, JUDGE_UNTIL - TICK)


def test_another_machine_or_conversation_changes_nothing(store: Store) -> None:
    build_world(store)
    with store.write() as transaction:
        judging, settled = judging_case(transaction), _settled(transaction)
    before = stored_cases(store)

    with write_on(store, DESKTOP) as transaction:
        assert not settle_case(transaction, judging, DECISION, SOON)
        assert not _leave(transaction, judging, SOON, CLOSE_AT)
        assert not decline_case(
            transaction, settled, "No.", now=SOON, closes_at=CLOSE_AT
        )
    with store.write() as transaction:
        elsewhere = CaseName(judging.case_id, OTHER_CONVERSATION)
        assert not settle_case(transaction, elsewhere, DECISION, SOON)
        assert not _leave(transaction, elsewhere, SOON, CLOSE_AT)
        elsewhere = CaseName(settled.case_id, OTHER_CONVERSATION)
        assert not decline_case(
            transaction, elsewhere, "No.", now=SOON, closes_at=CLOSE_AT
        )

    assert stored_cases(store) == before


def test_a_declined_case_keeps_its_decision_and_waits_anew(store: Store) -> None:
    closes_at = LATER + timedelta(days=7)
    with store.write() as transaction:
        name = _settled(transaction)
        assert decline_case(
            transaction, name, "I would rather ask.", now=LATER, closes_at=closes_at
        )

    case = case_at(store, name, LATER)

    assert case.status == CaseStatus(CaseState.FOR_PM, CaseReason.DECLINED, None, LATER)
    assert (case.decision, case.decision_no) == ("Take the second.", 1)
    assert (case.detail, case.closes_at) == ("I would rather ask.", closes_at)


def test_only_a_settled_case_is_declined(store: Store) -> None:
    with store.write() as transaction:
        names = [judging_case(transaction), for_pm_case(transaction)]
    before = stored_cases(store)

    with store.write() as transaction:
        for name in names:
            assert not decline_case(
                transaction, name, "No.", now=SOON, closes_at=CLOSE_AT
            )

    assert stored_cases(store) == before


def test_decisions_are_numbered_as_they_are_settled(store: Store) -> None:
    with store.write() as transaction:
        first, second = judging_case(transaction), judging_case(transaction)
        assert settle_case(transaction, second, DECISION, SOON)
        assert settle_case(transaction, first, DECISION, SOON)

    assert case_at(store, second, SOON).decision_no == 1
    assert case_at(store, first, SOON).decision_no == 2


def test_a_decision_is_numbered_above_the_marker_when_the_highest_is_gone(
    store: Store,
) -> None:
    with store.write() as transaction:
        for _ in range(3):
            _settled(transaction)
        transaction.execute("UPDATE pm_marker SET last_seen_decision = 3")
        sweep_cases(transaction, KEEP_UNTIL, TIMES)
        assert transaction.execute("SELECT COUNT(*) FROM cases").fetchone() == (0,)
        name = _settled(transaction)

    assert case_at(store, name, SOON).decision_no == 4


# --- his words ---------------------------------------------------------------


def test_his_words_close_every_case_of_the_conversation(store: Store) -> None:
    with store.write() as transaction:
        mine = [for_pm_case(transaction), for_pm_case(transaction)]
        other = for_pm_case(transaction, OTHER_CONVERSATION)
        settled, judging = _settled(transaction), judging_case(transaction)
        number = _write(transaction, "entry-new")

    for name in mine:
        case = case_at(store, name, LATER)
        assert case.status == CaseStatus(
            CaseState.CLOSED, CaseReason.TURN_LIMIT, CaseClosedReason.HE_WROTE, LATER
        )
        assert (case.closed_said, case.closed_words) == (number, "words of entry-new")
    assert case_at(store, other, SOON).status.state is CaseState.FOR_PM
    assert case_at(store, settled, SOON).status.state is CaseState.SETTLED
    assert case_at(store, judging, SOON).status.state is CaseState.JUDGING


def test_an_entry_the_transcript_held_leaves_that_case_open(store: Store) -> None:
    with store.write() as transaction:
        held = for_pm_case(transaction)
        older = for_pm_case(transaction, seen_entries=())
        _write(transaction, SEEN_ENTRY)

    assert case_at(store, held, LATER).status.state is CaseState.FOR_PM
    assert case_at(store, older, LATER).status.state is CaseState.CLOSED


def test_words_recorded_before_a_case_opened_leave_it_open(store: Store) -> None:
    with store.write() as transaction:
        name = for_pm_case(transaction)
        _write(transaction, "entry-repeated", OPENED_AT - TICK)

    assert case_at(store, name, LATER).status.state is CaseState.FOR_PM


def test_one_case_is_closed_with_words_already_there(store: Store) -> None:
    with store.write() as transaction:
        name, other = for_pm_case(transaction), for_pm_case(transaction)
        number = _say(transaction, "entry-1", SOON)
        record = get_said(transaction, number, LATER)
        assert record is not None
        close_case(transaction, name.case_id, record, LATER)

    assert case_at(store, name, LATER).closed_words == "words of entry-1"
    assert case_at(store, other, LATER).status.state is CaseState.FOR_PM


def test_words_from_the_page_close_the_conversation_they_are_given(
    store: Store,
) -> None:
    with store.write() as transaction:
        name, other = (
            for_pm_case(transaction),
            for_pm_case(transaction, OTHER_CONVERSATION),
        )
        # A record of the page's names no conversation of its own.
        number = record_page_words(
            transaction, "No, don't.", None, "key-1", now=LATER, expires_at=KEEP_UNTIL
        )
        record = get_said(transaction, number, LATER)
        assert record is not None
        close_cases(transaction, record, CONVERSATION, LATER, door=Door.PAGE)

    case = case_at(store, name, LATER)
    assert case.status.closed_reason is CaseClosedReason.HE_WROTE
    assert (case.closed_said, case.closed_words) == (number, "No, don't.")
    assert (case.closed_via, case.took_recommendation) == (Door.PAGE, False)
    assert case_at(store, other, LATER).status.state is CaseState.FOR_PM


# --- an answer and a dismissal (slice 324) -----------------------------------


def _answer(transaction: Transaction, name: CaseName, now: datetime = LATER) -> bool:
    return close_answered(
        transaction,
        name.case_id,
        "Teal.",
        said=None,
        door=Door.CLI,
        took=False,
        now=now,
    )


def _dismiss(transaction: Transaction, name: CaseName, now: datetime = LATER) -> bool:
    return close_dismissed(transaction, name.case_id, None, door=Door.MCP, now=now)


ENDINGS = pytest.mark.parametrize("end", [_answer, _dismiss])


def test_an_answer_on_the_page_closes_one_case(store: Store) -> None:
    with store.write() as transaction:
        name, other = for_pm_case(transaction), for_pm_case(transaction)
        assert close_answered(
            transaction,
            name.case_id,
            "Do it.",
            said=7,
            door=Door.PAGE,
            took=True,
            now=LATER,
        )

    case = case_at(store, name, LATER)
    assert case.status == CaseStatus(
        CaseState.CLOSED, CaseReason.TURN_LIMIT, CaseClosedReason.ANSWERED, LATER
    )
    assert (case.closed_said, case.closed_words) == (7, "Do it.")
    assert (case.closed_via, case.took_recommendation) == (Door.PAGE, True)
    assert case_at(store, other, LATER).status.state is CaseState.FOR_PM


def test_an_answer_from_a_terminal_has_no_record(store: Store) -> None:
    with store.write() as transaction:
        name = for_pm_case(transaction)
        assert _answer(transaction, name)

    case = case_at(store, name, LATER)
    assert (case.closed_said, case.closed_words) == (None, "Teal.")
    assert (case.closed_via, case.took_recommendation) == (Door.CLI, False)


@pytest.mark.parametrize("reason", [None, "It is done already."])
def test_a_dismissal_keeps_its_door_and_reason(
    store: Store, reason: str | None
) -> None:
    with store.write() as transaction:
        name = for_pm_case(transaction)
        assert close_dismissed(
            transaction, name.case_id, reason, door=Door.PAGE, now=LATER
        )

    case = case_at(store, name, LATER)
    assert case.status.closed_reason is CaseClosedReason.DISMISSED
    assert (case.closed_said, case.closed_words, case.closed_via) == (
        None,
        reason,
        Door.PAGE,
    )


@ENDINGS
def test_only_a_case_that_is_his_is_ended(
    store: Store, end: Callable[[Transaction, CaseName], bool]
) -> None:
    with store.write() as transaction:
        closed = for_pm_case(transaction)
        assert _dismiss(transaction, closed)
        names = [judging_case(transaction), _settled(transaction), closed]
    before = stored_cases(store)

    with store.write() as transaction:
        for name in (*names, CaseName(99, CONVERSATION)):
            assert not end(transaction, name)

    assert stored_cases(store) == before


@ENDINGS
def test_a_second_one_changes_nothing(
    store: Store, end: Callable[[Transaction, CaseName], bool]
) -> None:
    with store.write() as transaction:
        name = for_pm_case(transaction)
        assert _answer(transaction, name)
    before = stored_cases(store)

    with store.write() as transaction:
        assert not end(transaction, name)

    assert stored_cases(store) == before


# --- his first words ---------------------------------------------------------


def test_the_first_words_since_an_opening(store: Store) -> None:
    def first(transaction: Transaction, now: datetime = LATER) -> int | None:
        found = first_said_since(
            transaction, CONVERSATION, OPENED_AT, (SEEN_ENTRY,), now
        )
        return None if found is None else found.id

    with store.write() as transaction:
        _say(transaction, "entry-before", OPENED_AT - TICK)
        _say(transaction, SEEN_ENTRY, SOON)
        _say(transaction, "entry-elsewhere", SOON, OTHER_CONVERSATION)
        assert first(transaction) is None
        at_opening = _say(transaction, "entry-1", OPENED_AT)
        _say(transaction, "entry-2", SOON)

        assert first(transaction) == at_opening
        assert first(transaction, LATER + timedelta(days=31)) is None


# --- time --------------------------------------------------------------------


def _due(store: Store, now: datetime) -> bool:
    with store.read() as transaction:
        return sweep_due(transaction, now, RETENTION_DAYS, TIMES)


def _sweep(store: Store, now: datetime) -> None:
    with store.write() as transaction:
        sweep(transaction, now, RETENTION_DAYS, TIMES)


def test_the_sweep_stores_what_a_read_says(store: Store) -> None:
    with store.write() as transaction:
        name = judging_case(transaction)

    for moment in (JUDGE_UNTIL, CLOSE_AT):
        now = moment + timedelta(hours=5)
        said = case_at(store, name, now)
        _sweep(store, now)
        # Read as of its opening, a case shows the state that is stored.
        assert case_at(store, name, OPENED_AT) == said
        assert said.status.changed_at == moment


def test_one_sweep_ends_a_judgement_that_died_long_ago(store: Store) -> None:
    with store.write() as transaction:
        name = judging_case(transaction)

    _sweep(store, CLOSE_AT)

    assert case_at(store, name, OPENED_AT).status == CaseStatus(
        CaseState.CLOSED, CaseReason.NO_REPLY, CaseClosedReason.AGED, CLOSE_AT
    )


def test_the_sweep_deletes_only_cases_that_ended(store: Store) -> None:
    with store.write() as transaction:
        settled, closed = _settled(transaction), for_pm_case(transaction)
        _write(transaction, "entry-new")
        waiting = _settled(transaction)
        assert decline_case(
            transaction,
            waiting,
            "No.",
            now=KEEP_UNTIL - TICK,
            closes_at=KEEP_UNTIL + timedelta(days=7),
        )

    _sweep(store, KEEP_UNTIL - TICK)
    assert len(stored_cases(store)) == 3
    _sweep(store, KEEP_UNTIL)

    with store.read() as transaction:
        assert get_case(transaction, settled.case_id, KEEP_UNTIL) is None
        assert get_case(transaction, closed.case_id, KEEP_UNTIL) is None
    assert case_at(store, waiting, KEEP_UNTIL).status.state is CaseState.FOR_PM


def test_the_sweep_is_due_for_each_kind_and_not_before(store: Store) -> None:
    assert not _due(store, KEEP_UNTIL)

    with store.write() as transaction:
        judging_case(transaction)
    assert not _due(store, JUDGE_UNTIL - TICK)
    assert _due(store, JUDGE_UNTIL)

    _sweep(store, JUDGE_UNTIL)
    assert not _due(store, CLOSE_AT - TICK)
    assert _due(store, CLOSE_AT)

    _sweep(store, CLOSE_AT)
    assert not _due(store, KEEP_UNTIL - TICK)
    assert _due(store, KEEP_UNTIL)

    _sweep(store, KEEP_UNTIL)
    assert not _due(store, KEEP_UNTIL)


def test_a_removed_members_cases_end_as_any_other(store: Store) -> None:
    build_world(store)
    with store.write() as transaction:
        name = judging_case(transaction)
        transaction.execute("UPDATE cases SET member_id = ?", (ONE,))
        assert remove_member(transaction, ONE, SOON)

    assert case_at(store, name, SOON).opening.member_id == ONE
    _sweep(store, CLOSE_AT)
    assert case_at(store, name, CLOSE_AT).status.state is CaseState.CLOSED
    _sweep(store, KEEP_UNTIL)
    assert stored_cases(store) == []


@pytest.mark.parametrize(
    ("statement", "indexes"),
    [
        (sql_cases.LAPSE_JUDGEMENTS, ["cases_judging"]),
        (sql_cases.SELECT_AGING_QUESTIONS, ["cases_closing"]),
        (sql_cases.AGE_CASES, ["cases_closing"]),
        (sql_cases.DELETE_EXPIRED_CASES, ["cases_expires"]),
        (sql_cases.CLOSE_CASES, ["cases_of_conversation"]),
        (sql_cases.SETTLE_CASE, ["cases_decided"]),
        (sql_cases.SELECT_ORDERS_OF_SESSION, ["cases_ordering"]),
        (
            sql_cases.SELECT_CASES_DUE,
            ["cases_judging", "cases_closing", "cases_expires"],
        ),
    ],
)
def test_each_statement_searches_its_index(
    store: Store, statement: str, indexes: list[str]
) -> None:
    with store.read() as transaction:
        plan = [
            str(row[3])
            for row in transaction.execute(
                f"EXPLAIN QUERY PLAN {statement}", ("x",) * statement.count("?")
            )
        ]

    steps = " ".join(plan)
    assert all(f"INDEX {index} " in f"{steps} " for index in indexes), plan
    assert not any(step == "SCAN cases" for step in plan), plan
