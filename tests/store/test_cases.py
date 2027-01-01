"""A case and what it is at a moment (slice 320, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.case_ends import Judgement, leave_case, settle_case
from amoeba.store.case_values import (
    BasisKind,
    CaseClosedReason,
    CaseEntryPoint,
    CaseNeeds,
    CaseReason,
    CaseState,
)
from amoeba.store.cases import (
    CaseBasis,
    CaseStatus,
    MandateCase,
    get_case,
    open_mandate_case,
)
from amoeba.store.errors import NoActingMachineError, StoreRowError
from amoeba.store.machines import LOCAL_MACHINE_NAME
from amoeba.store.store import Store
from store.case_support import (
    CLOSE_AT,
    JUDGE_UNTIL,
    KEEP_UNTIL,
    OPENED,
    OPENED_AT,
    case_at,
    case_row,
    for_pm_case,
    insert_case_row,
    judging_case,
    new_case,
    stored_cases,
)

TICK = timedelta(microseconds=1)
SOON = OPENED_AT + timedelta(seconds=20)
BASIS = (
    CaseBasis(BasisKind.STANDING, 4, OPENED_AT, "Always review first.", None),
    CaseBasis(BasisKind.SAID, 9, OPENED_AT, "Yes.", "Merge it now?"),
    CaseBasis(BasisKind.RULE, None, OPENED_AT, "Commit often.", None, "CLAUDE.md"),
    CaseBasis(BasisKind.JUDGMENT, None, OPENED_AT, "Amoeba's own judgment", None),
)


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def test_a_case_being_judged_reads_back_whole(store: Store) -> None:
    with store.write() as transaction:
        name = judging_case(transaction)

    case = case_at(store, name, SOON)

    assert case.case_id == name.case_id
    assert case.opening == new_case()
    assert case.machine == LOCAL_MACHINE_NAME
    assert case.status == CaseStatus(CaseState.JUDGING, None, None, OPENED_AT)
    assert (case.opened_at, case.judge_by) == (OPENED_AT, JUDGE_UNTIL)
    assert (case.closes_at, case.expires_at) == (CLOSE_AT, KEEP_UNTIL)
    assert (case.model, case.judged_at, case.decision) == ("sonnet", None, None)
    assert (case.based_on, case.decision_no, case.detail) == ((), None, None)


def test_a_mandates_case_has_the_mandates_machine(store: Store) -> None:
    asks = MandateCase(
        mandate_id=3,
        member_id="consumer",
        machine="laptop",
        directory="/work/consumer",
        conversation_id="conversation-1",
        needs=CaseNeeds.DECISION,
        question="Stopped before 102. Go on?",
        recommendation="Go on",
    )
    with store.write() as transaction:
        number = open_mandate_case(
            transaction,
            asks,
            CaseReason.MANDATE_HELD,
            now=OPENED_AT,
            closes_at=CLOSE_AT,
            expires_at=KEEP_UNTIL,
        )
        others = [judging_case(transaction), for_pm_case(transaction)]
        case = get_case(transaction, number, SOON)
        rest = [get_case(transaction, name.case_id, SOON) for name in others]

    assert case is not None
    assert (case.machine, case.mandate_id) == ("laptop", 3)
    assert (case.needs, case.question) == (asks.needs, asks.question)
    assert (case.recommendation, case.opening.asked) == ("Go on", asks.question)
    assert case.opening.entry_point is CaseEntryPoint.MANDATE
    for other in rest:
        assert other is not None
        assert other.machine == LOCAL_MACHINE_NAME
        assert (other.mandate_id, other.needs) == (None, None)
        assert (other.question, other.recommendation) == (None, None)


def test_a_case_nobody_judges_is_the_users_from_the_start(store: Store) -> None:
    with store.write() as transaction:
        name = for_pm_case(transaction, reason=CaseReason.MEMBER_UNKNOWN)

    case = case_at(store, name, SOON)

    assert case.status == CaseStatus(
        CaseState.FOR_PM, CaseReason.MEMBER_UNKNOWN, None, OPENED_AT
    )
    assert (case.judge_by, case.model, case.closes_at) == (None, None, CLOSE_AT)


def test_a_settled_case_reads_back_with_its_basis(store: Store) -> None:
    judgement = Judgement("Take the second.", BASIS, 0.013, 8.5)
    with store.write() as transaction:
        name = judging_case(transaction)
        assert settle_case(transaction, name, judgement, SOON)

    case = case_at(store, name, CLOSE_AT + timedelta(days=1))

    assert case.status == CaseStatus(CaseState.SETTLED, None, None, SOON)
    assert (case.decision, case.based_on) == ("Take the second.", BASIS)
    assert (case.cost_usd, case.seconds) == (0.013, 8.5)
    assert (case.judged_at, case.decision_no) == (SOON, 1)


def test_a_case_left_to_the_user_reads_back_with_its_reason(store: Store) -> None:
    closes_at = SOON + timedelta(days=7)
    with store.write() as transaction:
        name = judging_case(transaction)
        assert leave_case(
            transaction,
            name,
            Judgement("It is a choice of taste.", seconds=3.0),
            CaseReason.LEFT_TO_PM,
            detail="more",
            now=SOON,
            closes_at=closes_at,
        )

    case = case_at(store, name, SOON)

    assert case.status == CaseStatus(
        CaseState.FOR_PM, CaseReason.LEFT_TO_PM, None, SOON
    )
    assert (case.decision, case.detail) == ("It is a choice of taste.", "more")
    assert (case.closes_at, case.decision_no) == (closes_at, None)


NO_REPLY = CaseStatus(CaseState.FOR_PM, CaseReason.NO_REPLY, None, JUDGE_UNTIL)


@pytest.mark.parametrize(
    ("now", "expected"),
    [
        (JUDGE_UNTIL - TICK, CaseStatus(CaseState.JUDGING, None, None, OPENED_AT)),
        (JUDGE_UNTIL, NO_REPLY),
        (CLOSE_AT - TICK, NO_REPLY),
        (
            CLOSE_AT,
            CaseStatus(
                CaseState.CLOSED, CaseReason.NO_REPLY, CaseClosedReason.AGED, CLOSE_AT
            ),
        ),
    ],
)
def test_a_read_works_out_what_fell_due_and_writes_nothing(
    store: Store, now: datetime, expected: CaseStatus
) -> None:
    with store.write() as transaction:
        name = judging_case(transaction)
    before = stored_cases(store)

    assert case_at(store, name, now).status == expected
    assert stored_cases(store) == before


def test_a_number_with_no_case_is_none(store: Store) -> None:
    with store.read() as transaction:
        assert get_case(transaction, 7, SOON) is None


@pytest.mark.parametrize("column", ["requests", "based_on"])
def test_an_unreadable_list_is_an_error_without_its_text(
    store: Store, column: str
) -> None:
    row = case_row(CaseState.JUDGING, **{column: "[his private words"})
    with store.write() as transaction:
        number = insert_case_row(transaction, row)

    with store.read() as transaction, pytest.raises(StoreRowError) as raised:
        get_case(transaction, number, SOON)

    assert column in str(raised.value)
    assert "private" not in str(raised.value)


def test_a_basis_from_before_rules_has_no_path(store: Store) -> None:
    stored = (
        f'[{{"kind": "said", "number": 9, "given_at": "{OPENED}", '
        '"text": "Yes.", "question": null}]'
    )
    with store.write() as transaction:
        number = insert_case_row(
            transaction, case_row(CaseState.JUDGING, based_on=stored)
        )

    with store.read() as transaction:
        case = get_case(transaction, number, OPENED_AT)

    assert case is not None
    assert case.based_on == (CaseBasis(BasisKind.SAID, 9, OPENED_AT, "Yes.", None),)


def test_a_store_with_no_caller_opens_no_case(tmp_path: Path) -> None:
    with (
        Store.open(tmp_path / "amoeba.sqlite3") as opened,
        opened.write() as transaction,
        pytest.raises(NoActingMachineError, match="cases"),
    ):
        judging_case(transaction)
