"""The sweep of the mandates: one whose time is over ends, and one whose session is
gone is held (slice 325, D7, D9)."""

from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store import sql_machine_runs, sql_mandates
from amoeba.store.case_sweep import cases_due, sweep_cases
from amoeba.store.case_values import (
    CaseClosedReason,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.cases import Case, case_from_row
from amoeba.store.machine_runs import put_machine_runs, reported_running_at
from amoeba.store.machines import LOCAL_MACHINE_NAME
from amoeba.store.mandate_rows import Mandate
from amoeba.store.mandate_steps import claim_step, last_step
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepPhase,
    StepState,
)
from amoeba.store.mandates import get_mandate, set_closes_at
from amoeba.store.row_values import encode_timestamp
from amoeba.store.session_notices import notices_of_session
from amoeba.store.session_reports import add_report
from amoeba.store.sessions import get_session
from amoeba.store.sql_cases import CASE_COLUMNS
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ReportSource, SessionState
from store.case_support import CONVERSATION, case_row, insert_case_row
from store.mandate_support import another, given, held, read_back
from store.message_support import NOW, seed_members
from store.sweep_support import TIMES
from store.user_message_support import SESSION, STALE, beat

SILENT = timedelta(seconds=TIMES.silent_seconds)
OPEN = timedelta(days=TIMES.open_days)
KEEP = timedelta(days=TIMES.keep_days)
TICK = timedelta(microseconds=1)
#: The session was heard from at ``NOW``, so from here on it is lost.
GONE = NOW + STALE + timedelta(minutes=1)
HERE = another(machine=LOCAL_MACHINE_NAME)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            seed_members(transaction, "consumer")
            _in_conversation(transaction, CONVERSATION)
        yield opened


def _in_conversation(
    transaction: Transaction, conversation: str, now: datetime = NOW
) -> None:
    beat(transaction, member_id="consumer", now=now)
    session = get_session(transaction, SESSION)
    assert session is not None
    add_report(
        transaction,
        session,
        state=SessionState.WAITING,
        line=None,
        source=ReportSource.HOOK,
        hook_order=1,
        conversation_id=conversation,
        now=now,
    )


def _given(store: Store) -> int:
    with store.write() as transaction:
        mandate = given(transaction, HERE, now=NOW, closes_at=NOW + OPEN)
    return mandate.mandate_id


def _claimed(store: Store) -> tuple[int, str]:
    """A mandate that is on a step, and the step's run."""
    number = _given(store)
    with store.write() as transaction:
        step = claim_step(transaction, number, 100, StepPhase.BUILD, NOW)
    assert step is not None
    return number, step.run_id


def _report(
    store: Store, run_id: str, status: str, now: datetime, **more: str | None
) -> None:
    runs: list[dict[str, str | None]] = [{"run_id": "another", "status": "running"}]
    runs.append({"run_id": run_id, "status": status, **more})
    _report_text(store, json.dumps({"open_runs": runs}), now)


def _report_text(store: Store, document: str, now: datetime) -> None:
    with store.write() as transaction:
        put_machine_runs(transaction, document, now)


def _sweep(store: Store, now: datetime) -> bool:
    """Sweep; whether the check said that there was anything to do."""
    with store.read() as transaction:
        due = cases_due(transaction, now, TIMES)
    with store.write() as transaction:
        sweep_cases(transaction, now, TIMES)
        # What was due is done: the same moment has nothing left.
        assert not cases_due(transaction, now, TIMES)
    return due


def _mandate(store: Store, number: int) -> Mandate:
    with store.read() as transaction:
        return read_back(transaction, number)


def _cases(store: Store, now: datetime) -> list[Case]:
    with store.read() as transaction:
        rows = transaction.execute(
            f"SELECT {CASE_COLUMNS} FROM cases ORDER BY case_id"  # noqa: S608
        ).fetchall()
    return [case_from_row(row, now) for row in rows]


def _hold_reason(store: Store, number: int) -> HoldReason | None:
    return _mandate(store, number).hold_reason


# --- its time is over -------------------------------------------------------------


def test_a_hold_whose_time_is_over_ends_with_its_mandate(store: Store) -> None:
    ends = NOW + OPEN
    number, _ = _claimed(store)
    with store.write() as transaction:
        mandate = read_back(transaction, number)
        held(transaction, mandate, now=NOW, closes_at=ends)
        _in_conversation(transaction, CONVERSATION, ends)

    assert not _sweep(store, ends - TICK)
    assert _sweep(store, ends)

    mandate = _mandate(store, number)
    assert (mandate.state, mandate.end_reason) == (MandateState.ENDED, MandateEnd.AGED)
    assert mandate.state_changed_at == ends
    with store.read() as transaction:
        step = last_step(transaction, number)
        # Its session is live, and is not told.
        assert notices_of_session(transaction, SESSION, None) == ()
    assert step is not None
    assert step.state is StepState.LEFT
    hold, says_so = _cases(store, ends)
    assert hold.status.closed_reason is CaseClosedReason.AGED
    assert hold.status.changed_at == ends
    assert says_so.status.state is CaseState.FOR_PM
    assert says_so.status.reason is CaseReason.MANDATE_ENDED
    assert (says_so.needs, says_so.recommendation) == (CaseNeeds.DECISION, None)
    assert says_so.mandate_id == number
    assert "initiative 100 has ended" in says_so.opening.asked
    assert "for 7 days" in says_so.opening.asked
    assert (says_so.closes_at, says_so.expires_at) == (ends + OPEN, ends + KEEP)


def test_a_mandate_and_the_case_it_waits_for_end_together(store: Store) -> None:
    asked_at = NOW + timedelta(days=2)
    ends = asked_at + OPEN
    number = _given(store)
    with store.write() as transaction:
        _in_conversation(transaction, CONVERSATION, ends)
        insert_case_row(
            transaction,
            case_row(
                CaseState.FOR_PM,
                opened_at=encode_timestamp(asked_at),
                closes_at=encode_timestamp(ends),
            ),
        )
        # As the look that found the case has moved it.
        set_closes_at(transaction, number, ends)

    assert _sweep(store, ends)

    assert _mandate(store, number).end_reason is MandateEnd.AGED
    question, says_so = _cases(store, ends)
    assert question.status.closed_reason is CaseClosedReason.AGED
    assert says_so.status.reason is CaseReason.MANDATE_ENDED
    with store.read() as transaction:
        notices = notices_of_session(transaction, SESSION, None)
    assert [notice.notice.case_id for notice in notices] == [question.case_id]


def test_the_case_that_says_so_ends_by_age_as_any_other(store: Store) -> None:
    _given(store)
    _sweep(store, NOW + OPEN)

    assert _sweep(store, NOW + OPEN * 2)

    (says_so,) = _cases(store, NOW + OPEN * 2)
    assert says_so.status.closed_reason is CaseClosedReason.AGED


def test_an_ended_mandate_is_deleted_with_its_steps_after_the_keep_days(
    store: Store,
) -> None:
    number, _ = _claimed(store)
    ended = NOW + OPEN
    _sweep(store, ended)

    _sweep(store, ended + KEEP - TICK)
    assert _mandate(store, number).state is MandateState.ENDED

    assert _sweep(store, ended + KEEP)
    with store.read() as transaction:
        assert get_mandate(transaction, number) is None
        assert last_step(transaction, number) is None


# --- its session is gone ----------------------------------------------------------


def test_a_mandate_with_a_live_session_is_left_alone(store: Store) -> None:
    number = _given(store)

    assert not _sweep(store, NOW + STALE - TICK)

    assert _mandate(store, number).lost_at is None


def test_a_mandate_is_held_once_its_session_is_gone_for_long_enough(
    store: Store,
) -> None:
    number = _given(store)

    assert _sweep(store, GONE)
    assert _mandate(store, number).lost_at == GONE
    assert not _sweep(store, GONE + SILENT - TICK)
    assert _hold_reason(store, number) is None

    now = GONE + SILENT
    assert _sweep(store, now)

    mandate = _mandate(store, number)
    assert mandate.hold_reason is HoldReason.SESSION_ENDED
    assert mandate.closes_at == now + OPEN
    (case,) = _cases(store, now)
    assert (case.needs, case.recommendation) == (CaseNeeds.BY_HAND, None)
    assert case.status.reason is CaseReason.MANDATE_HELD
    assert (case.closes_at, case.expires_at) == (now + OPEN, now + KEEP)
    assert not _sweep(store, now + timedelta(hours=5))


def test_a_laptop_that_wakes_in_time_is_no_end(store: Store) -> None:
    number = _given(store)
    _sweep(store, GONE)
    wakes = GONE + SILENT - TICK
    with store.write() as transaction:
        beat(transaction, member_id="consumer", now=wakes)

    assert _sweep(store, wakes)
    assert _mandate(store, number).lost_at is None

    # The wait begins anew when it is gone again.
    gone_again = wakes + STALE + TICK
    _sweep(store, gone_again)
    _sweep(store, gone_again + SILENT - TICK)
    assert _hold_reason(store, number) is None


def test_after_clear_the_mandate_is_without_its_session(store: Store) -> None:
    number = _given(store)
    with store.write() as transaction:
        _in_conversation(transaction, "conversation-after-clear")
    assert _sweep(store, NOW)
    with store.write() as transaction:
        beat(transaction, member_id="consumer", now=NOW + SILENT)

    _sweep(store, NOW + SILENT)

    assert _hold_reason(store, number) is HoldReason.SESSION_ENDED


def test_a_held_mandate_is_not_held_again(store: Store) -> None:
    number = _given(store)
    with store.write() as transaction:
        held(transaction, read_back(transaction, number), closes_at=NOW + OPEN)

    _sweep(store, GONE)
    _sweep(store, GONE + SILENT)

    assert _hold_reason(store, number) is HoldReason.STOP
    assert len(_cases(store, GONE + SILENT)) == 1


# --- what the machine reports of the run ------------------------------------------


def test_no_hold_while_the_machine_reports_the_run_as_running(store: Store) -> None:
    number, run_id = _claimed(store)
    now = GONE
    for _ in range(12):
        _report(store, run_id, "running", now)
        _sweep(store, now)
        now += timedelta(minutes=10)
    last = now - timedelta(minutes=10)
    assert last - GONE >= timedelta(hours=1, minutes=50)
    assert _hold_reason(store, number) is None

    _report(store, run_id, "paused", now)
    assert not _sweep(store, now)
    assert not _sweep(store, last + SILENT - TICK)
    assert _sweep(store, last + SILENT)

    assert _hold_reason(store, number) is HoldReason.SESSION_ENDED


def test_a_report_that_is_too_old_says_nothing(store: Store) -> None:
    number, run_id = _claimed(store)
    _report(store, run_id, "running", NOW)
    _sweep(store, GONE)

    _sweep(store, GONE + SILENT)

    assert _hold_reason(store, number) is HoldReason.SESSION_ENDED


@pytest.mark.parametrize(
    "document",
    [
        "not json",
        "[]",
        "null",
        "{}",
        '{"open_runs": null}',
        '{"open_runs": "running"}',
        '{"open_runs": ["running", 3, null, []]}',
        '{"listing_problem": "sq was not found", "open_runs": []}',
    ],
)
def test_a_report_that_cannot_be_read_says_nothing(store: Store, document: str) -> None:
    number, run_id = _claimed(store)
    _sweep(store, GONE)
    now = GONE + SILENT
    _report_text(store, document, now)
    with store.read() as transaction:
        assert reported_running_at(transaction, LOCAL_MACHINE_NAME, run_id) is None

    _sweep(store, now)

    assert _hold_reason(store, number) is HoldReason.SESSION_ENDED


@pytest.mark.parametrize(
    ("liveness", "goes"),
    [("live", True), (None, True), ("orphaned", False), ("stale", False)],
)
def test_a_run_that_lost_its_process_does_not_go(
    store: Store, liveness: str | None, goes: bool
) -> None:
    """A report from before the liveness was in it does not say, and counts."""
    _, run_id = _claimed(store)
    _report(store, run_id, "running", NOW, liveness=liveness)

    with store.read() as transaction:
        found = reported_running_at(transaction, LOCAL_MACHINE_NAME, run_id)

    assert found == (NOW if goes else None)


def test_only_the_mandates_own_machine_says_that_its_run_goes(store: Store) -> None:
    _, run_id = _claimed(store)
    _report(store, run_id, "running", NOW)

    with store.read() as transaction:
        assert reported_running_at(transaction, LOCAL_MACHINE_NAME, run_id) == NOW
        assert reported_running_at(transaction, "studio", run_id) is None
        assert reported_running_at(transaction, LOCAL_MACHINE_NAME, "gone") is None


# --- the statements ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("statement", "parameters"),
    [
        (sql_mandates.SELECT_OLD_MANDATE, ("t",)),
        (sql_mandates.DELETE_OLD_MANDATES, ("t",)),
        (sql_mandates.DELETE_STEPS_OF_OLD_MANDATES, ("t",)),
        (sql_machine_runs.SELECT_RUNNING_AT, ("laptop", "run-1")),
    ],
)
def test_each_statement_searches_an_index(
    store: Store, statement: str, parameters: tuple[str, ...]
) -> None:
    with store.read() as transaction:
        plan = [
            str(row[3])
            for row in transaction.execute(
                f"EXPLAIN QUERY PLAN {statement}", parameters
            )
        ]
    scans = [step for step in plan if step.startswith("SCAN") and "run" not in step]
    assert scans == ["SCAN CONSTANT ROW"] * len(scans)
