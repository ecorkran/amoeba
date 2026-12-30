"""Cases in ``activity``: lines, records and filters (slice 320, D4, D7)."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator, Sequence
from dataclasses import asdict
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store.activity_cases import add_case, seed_cases
from store.activity_world import (
    ALPHA,
    BETA,
    BOTH,
    DESKTOP,
    HEIR,
    LOCAL,
    OLD,
    ONE,
    READ_AT,
    REUSED_NAME,
    TWO,
    at,
    remove_old_machine,
)
from store.case_support import case_order, look_up, stored_cases
from store.user_message_support import STALE_SECONDS

from amoeba.operations.activity_models import (
    ActivityLineView,
    ActivityOutcome,
    ActivityRecord,
)
from amoeba.operations.case_models import CaseView
from amoeba.operations.decisions import decisions
from amoeba.operations.member_name import MemberName
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.said_models import SAID_NOTICE
from amoeba.store.case_look_ups import encode_look_ups
from amoeba.store.case_orders import CaseOrder, encode_orders
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.cases import get_case
from amoeba.store.message_sweep import sweep
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ActivityEvent
from operations.activity_rig import ask_activity, ids, listed, world_store

OPENED, CLOSED = ActivityEvent.CASE_OPENED, ActivityEvent.CASE_CLOSED
KEEP_DAYS = 30


@pytest.fixture
def world(tmp_path: Path) -> Iterator[Store]:
    with world_store(tmp_path) as opened:
        yield opened


@pytest.fixture
def cases(world: Store) -> Store:
    seed_cases(world)
    return world


def _record(store: Store, number: int, now: datetime = READ_AT) -> ActivityRecord:
    result = ask_activity(store, now, record=f"case:{number}")
    assert result.outcome is ActivityOutcome.SHOWN, result.problems
    assert result.notice == f"{QUOTED_DATA_NOTICE}\n\n{SAID_NOTICE}"
    assert result.record is not None
    return result.record


def _case(store: Store, number: int, now: datetime = READ_AT) -> CaseView:
    view = _record(store, number, now).case
    assert view is not None
    return view


def _only(store: Store, event: ActivityEvent, now: datetime) -> ActivityLineView:
    (line,) = [line for line in listed(store, now).lines if line.event is event]
    return line


def _sweep(store: Store, now: datetime) -> None:
    with store.write() as transaction:
        sweep(transaction, now, KEEP_DAYS, STALE_SECONDS)


def test_a_record_and_its_lines_say_the_same_of_every_case(cases: Store) -> None:
    lines = listed(cases, kind="case").lines
    states: set[CaseState] = set()
    for line in lines:
        view = _case(cases, int(line.id))
        states.add(view.state)
        assert (view.asked, view.machine, view.programs, view.member) == (
            line.about,
            line.machine,
            line.programs,
            line.member,
        )
        assert view.state == line.state
        if line.event is OPENED:
            assert view.reason == line.detail
            assert (view.decision or view.detail) == line.text
        else:
            assert view.closed is not None
            assert (view.closed.reason, view.closed.at) == (line.detail, line.at)
            assert view.closed.words == line.text
    assert states == set(CaseState)


def test_a_record_is_the_stored_case_whole(cases: Store) -> None:
    with cases.read() as transaction:
        stored = get_case(transaction, 5, READ_AT)
    assert stored is not None

    assert _case(cases, 5) == CaseView.from_case(
        stored, MemberName(id=TWO, name="two"), (BETA,), (), ()
    )
    record = _record(cases, 5)
    assert (record.machine, record.session) == (DESKTOP, None)


def test_a_judgement_that_never_came_is_the_pms_with_nothing_written(
    world: Store,
) -> None:
    with world.write() as transaction:
        add_case(transaction, CaseState.JUDGING, at(1), judge_by=at(3), closes_at=at(9))
    before = stored_cases(world)

    seen = [
        (line.state, line.detail)
        for minute in (2.9, 3, 9)
        for line in (_only(world, OPENED, at(minute)),)
    ]

    assert seen == [
        ("judging", None),
        ("for_pm", "no_reply"),
        ("closed", "no_reply"),
    ]
    assert _case(world, 1, at(3)).not_judged
    assert stored_cases(world) == before


def test_an_aged_case_gets_its_closing_line_at_the_time_it_fell_due(
    world: Store,
) -> None:
    with world.write() as transaction:
        add_case(transaction, CaseState.FOR_PM, at(1), closes_at=at(9))
    # Read late, before the sweep: closed on its line and record, with no line yet.
    (before,) = listed(world, at(20)).lines
    assert (before.event, before.state) == (OPENED, "closed")
    closing = _case(world, 1, at(20)).closed
    assert closing is not None
    assert (closing.reason, closing.at) == (CaseClosedReason.AGED, at(9))

    _sweep(world, at(20))

    line = _only(world, CLOSED, at(20))
    assert (line.at, line.state, line.detail, line.text) == (
        at(9),
        "closed",
        "aged",
        None,
    )
    assert _case(world, 1, at(20)).closed == closing


def test_the_filters_take_a_cases_member_program_and_machine(cases: Store) -> None:
    def found(**narrowed: str) -> set[str]:
        return set(ids(listed(cases, **narrowed)))

    assert found(member=ONE) == {"1"}
    assert found(member=BOTH) == {"3"}
    assert found(member=HEIR) == {"6"}
    assert found(program=ALPHA) == {"1", "3"}
    assert found(program=BETA) == {"2", "3", "5", "6", "7"}
    # The one in no member's checkout is under its machine.
    assert found(machine=DESKTOP) == {"2", "4", "5", "7"}
    assert found(machine=LOCAL) == {"1", "3"}


def test_a_case_with_no_member_opens_as_a_record(cases: Store) -> None:
    record = _record(cases, 4)

    assert record.member is None
    assert record.case is not None
    assert (record.case.member, record.case.programs) == (None, ())
    assert record.case.reason is CaseReason.NO_REPLY


def test_a_machine_only_a_case_names_can_be_asked_for(world: Store) -> None:
    with world.write() as transaction:
        add_case(transaction, CaseState.SETTLED, at(1), member=HEIR, machine=OLD)
    remove_old_machine(world, at(2))

    (line,) = listed(world, machine=OLD).lines

    assert line.machine == OLD
    assert line.member == MemberName(id=HEIR, name=REUSED_NAME)


def test_an_expired_case_is_no_longer_kept(cases: Store) -> None:
    _sweep(cases, READ_AT + timedelta(days=101))

    result = ask_activity(cases, record="case:2")

    assert result.outcome is ActivityOutcome.REJECTED


def test_a_record_has_what_was_looked_up_in_the_order_it_was_asked(
    world: Store,
) -> None:
    asked = (
        look_up(1),
        look_up(2, known=False),
        look_up(3, known=False).model_copy(update={"answer": "", "seconds": None}),
    )
    with world.write() as transaction:
        add_case(transaction, CaseState.SETTLED, at(1), look_ups=encode_look_ups(asked))

    shown = _case(world, 1).look_ups

    assert [each.model_dump() for each in shown] == [
        each.model_dump() for each in asked
    ]


def test_a_case_from_before_the_look_ups_has_none(cases: Store) -> None:
    assert _case(cases, 5).look_ups == ()


def test_a_record_has_what_the_decision_orders_and_the_checks_model(
    world: Store,
) -> None:
    orders = (
        case_order("release", said=1),
        CaseOrder("spend", "the replay", 5.0, None, None, "no limit is stated"),
    )
    with world.write() as transaction:
        add_case(
            transaction,
            CaseState.SETTLED,
            at(1),
            orders=encode_orders(orders),
            check_model="opus",
        )

    shown = _case(world, 1)

    assert [each.model_dump() for each in shown.orders] == [
        asdict(order) for order in orders
    ]
    assert shown.check_model == "opus"


def test_a_case_from_before_the_check_has_no_orders_and_no_check_model(
    cases: Store,
) -> None:
    shown = _case(cases, 5)

    assert (shown.orders, shown.check_model) == ((), None)


def test_only_the_record_of_a_case_reads_its_look_ups_and_orders(
    cases: Store, monkeypatch: pytest.MonkeyPatch
) -> None:
    ran: list[str] = []
    execute = Transaction.execute

    def noted(
        self: Transaction, statement: str, parameters: Sequence[object] = ()
    ) -> sqlite3.Cursor:
        ran.append(statement)
        return execute(self, statement, parameters)

    monkeypatch.setattr(Transaction, "execute", noted)

    assert decisions(cases, {}, now=READ_AT).cases
    assert listed(cases, kind="case").lines
    assert listed(cases, unread=True).lines
    assert ran
    for column in ("look_ups", "orders"):
        assert not [statement for statement in ran if column in statement]

    _case(cases, 5)
    for column in ("look_ups", "orders"):
        assert len([statement for statement in ran if column in statement]) == 1
