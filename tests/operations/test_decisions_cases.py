"""Decided cases in ``decisions`` and their marker in ``mark_read`` (slice 320, D6)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store.decision_support import FIRST, automatic_answer
from store.message_support import NOW, PROGRAM
from store.seed import insert_program

from amoeba.operations.case_models import DecidedCase
from amoeba.operations.decisions import DecisionsOutcome, DecisionsResult, decisions
from amoeba.operations.mark_read import MarkReadOutcome, MarkReadResult, mark_read
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.said_models import SAID_NOTICE
from amoeba.operations.steps.models_cases import CaseDeclineOutcome, CaseSettleOutcome
from amoeba.store.case_values import BasisKind, CaseReason, CaseState
from amoeba.store.machines import LOCAL_MACHINE_NAME
from amoeba.store.programs import remove_member
from amoeba.store.standing import give_standing, withdraw_standing
from amoeba.store.store import Store
from amoeba.store.vocabulary import StandingReach
from operations.case_steps_support import (
    ASKED,
    DECISION,
    KEEP_DAYS,
    OPEN_DAYS,
    CaseRig,
    check_document,
    order_document,
)
from operations.message_support import (
    RECIPIENT,
    RECIPIENT_NAME,
    open_message_store,
)

OTHER_PROGRAM = "elsewhere"
MINUTE = timedelta(minutes=1)
NO_MEMBER = {"not_a_project": "no project here"}


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> CaseRig:
    return CaseRig(store)


def _listed(rig: CaseRig, **document: object) -> DecisionsResult:
    result = decisions(rig.store, document, now=rig.now)
    assert result.outcome is DecisionsOutcome.LISTED, result.problems
    return result


def _numbers(result: DecisionsResult) -> list[tuple[int, int]]:
    return [(case.case, case.decision_no) for case in result.cases]


def _settled(rig: CaseRig, **changed: object) -> int:
    case, _ = rig.open_judged(**changed)
    assert rig.settle(case) is CaseSettleOutcome.SETTLED
    return case


def _markers(result: MarkReadResult) -> tuple[int | None, ...]:
    return (
        result.previous,
        result.current,
        result.cases_previous,
        result.cases_current,
    )


def test_a_settled_case_is_listed_with_what_it_rests_on(rig: CaseRig) -> None:
    given = NOW - timedelta(days=3)
    with rig.store.write() as transaction:
        standing, _ = give_standing(
            transaction, "Review first.", StandingReach.ALL, None, None, given
        )
    said = rig.say("entry-1", "Run every review.", question="Shall I go on?")
    case, _ = rig.open_judged()
    rig.later(MINUTE)
    rig.settle(case, standing=standing, said=said)
    # What it rests on is what it said then (Test Case).
    with rig.store.write() as transaction:
        withdraw_standing(transaction, standing, "changed my mind", rig.now)

    result = _listed(rig)

    (shown,) = result.cases
    assert shown.model_dump(exclude={"based_on"}) == {
        "case": case,
        "decision_no": 1,
        "decided_at": NOW + MINUTE,
        "member": {"id": RECIPIENT, "name": RECIPIENT_NAME},
        "programs": (PROGRAM,),
        "machine": LOCAL_MACHINE_NAME,
        "directory": "/work",
        "asked": ASKED,
        "decision": DECISION,
        "state": CaseState.SETTLED,
        "reason": None,
        "detail": None,
    }
    assert [item.model_dump() for item in shown.based_on] == [
        {
            "kind": BasisKind.STANDING,
            "number": standing,
            "given_at": given,
            "text": "Review first.",
            "question": None,
            "path": None,
        },
        {
            "kind": BasisKind.SAID,
            "number": said,
            "given_at": NOW,
            "text": "Run every review.",
            "question": "Shall I go on?",
            "path": None,
        },
    ]
    assert (result.cases_read_through, result.cases_marker) == (1, 0)
    assert result.notice == f"{QUOTED_DATA_NOTICE}\n\n{SAID_NOTICE}"


def test_a_declined_case_stays_listed_and_one_never_settled_is_not(
    rig: CaseRig,
) -> None:
    declined = _settled(rig)
    assert rig.decline(declined) is CaseDeclineOutcome.DECLINED
    left, _ = rig.open_judged()
    rig.settle(left, verdict="for_pm", text="This one is yours.")
    withheld, _ = rig.open_judged()
    rig.settle(withheld, check=check_document(order_document("release")))
    unclear, _ = rig.open_judged()
    rig.settle(unclear, verdict="unclear", detail="Which one?")
    unchecked, _ = rig.open_judged()
    rig.settle(unchecked, verdict="unchecked", detail="the model took too long")
    rig.open_judged()
    rig.open(unjudged="turn_limit")

    (shown,) = _listed(rig).cases

    assert shown.case == declined
    assert (shown.state, shown.reason) == (CaseState.FOR_PM, CaseReason.DECLINED)
    assert shown.detail == "I would rather you decide."
    # Its wait has ended, though no sweep recorded it (D4).
    rig.later(OPEN_DAYS)
    (shown,) = _listed(rig).cases
    assert shown.state is CaseState.CLOSED


def test_answers_alone_carry_no_notice_and_no_case(rig: CaseRig) -> None:
    seq = automatic_answer(rig.store, FIRST, RECIPIENT, 1)

    result = _listed(rig)

    assert (result.read_through, result.cases, result.cases_read_through) == (
        seq,
        (),
        None,
    )
    assert result.cases_marker == 0
    assert result.notice is None


def test_since_lists_by_the_time_of_the_decision(rig: CaseRig) -> None:
    _settled(rig)
    late, _ = rig.open_judged()
    rig.later(MINUTE)
    rig.settle(late)

    result = _listed(rig, since=rig.now.isoformat())

    assert _numbers(result) == [(late, 2)]
    # Not from the marker, so nothing says how far it was read.
    assert result.cases_read_through is None
    assert result.cases_marker == 0


def test_a_program_narrows_the_cases(rig: CaseRig) -> None:
    mine = _settled(rig)
    nobodys = _settled(rig, here=NO_MEMBER)
    with rig.store.write() as transaction:
        insert_program(
            transaction,
            program_id=OTHER_PROGRAM,
            concept_member=None,
            concept_path=None,
            registered_at=NOW,
            updated_at=NOW,
        )

    narrowed = _listed(rig, program=PROGRAM)

    assert _numbers(narrowed) == [(mine, 1)]
    assert narrowed.cases_read_through is None
    assert _listed(rig, program=OTHER_PROGRAM).cases == ()
    everything = _listed(rig)
    assert _numbers(everything) == [(mine, 1), (nobodys, 2)]
    assert (everything.cases[1].member, everything.cases[1].programs) == (None, ())


def test_a_removed_members_cases_keep_its_name_and_program(rig: CaseRig) -> None:
    case = _settled(rig)
    with rig.store.write() as transaction:
        assert remove_member(transaction, RECIPIENT, rig.now)

    (shown,) = _listed(rig, program=PROGRAM).cases

    assert shown.case == case
    assert shown.member is not None
    assert shown.member.name == RECIPIENT_NAME


def test_an_earlier_case_settled_after_a_later_was_read_is_unread(
    rig: CaseRig,
) -> None:
    earlier, _ = rig.open_judged()
    later = _settled(rig)
    read = _listed(rig)
    assert _numbers(read) == [(later, 1)]
    mark_read(rig.store, {"cases_through": read.cases_read_through})
    rig.settle(earlier)

    after = _listed(rig)

    assert _numbers(after) == [(earlier, 2)]
    assert (after.cases_marker, after.cases_read_through) == (1, 2)


def test_each_marker_moves_by_its_own_number(rig: CaseRig) -> None:
    seq = automatic_answer(rig.store, FIRST, RECIPIENT, 1)
    _settled(rig)
    _settled(rig)

    cases = mark_read(rig.store, {"cases_through": 1})
    answers = mark_read(rig.store, {"through": seq})
    both = mark_read(rig.store, {"through": seq, "cases_through": 2})
    again = mark_read(rig.store, {"through": 0, "cases_through": 0})

    assert _markers(cases) == (None, None, 0, 1)
    assert _markers(answers) == (0, seq, None, None)
    # One of the two moved.
    assert _markers(both) == (seq, seq, 1, 2)
    assert _markers(again) == (seq, seq, 2, 2)
    assert [each.outcome for each in (cases, answers, both, again)] == [
        MarkReadOutcome.MOVED,
        MarkReadOutcome.MOVED,
        MarkReadOutcome.MOVED,
        MarkReadOutcome.UNCHANGED,
    ]
    assert _listed(rig).cases == ()


@pytest.mark.parametrize("above", ["through", "cases_through"])
def test_a_number_too_high_moves_neither_marker(rig: CaseRig, above: str) -> None:
    seq = automatic_answer(rig.store, FIRST, RECIPIENT, 1)
    _settled(rig)
    document = {"through": seq, "cases_through": 1}

    result = mark_read(rig.store, {**document, above: 99})

    assert result.outcome is MarkReadOutcome.REJECTED
    assert result.rejection is RejectCode.BEYOND_LAST_RECORD
    (problem,) = result.problems
    assert problem.startswith(f"{above} 99 is beyond")
    assert _markers(result) == (0, 0, 0, 0)
    listed = _listed(rig)
    assert (listed.marker, listed.cases_marker) == (0, 0)


def test_both_numbers_too_high_are_both_named(rig: CaseRig) -> None:
    result = mark_read(rig.store, {"through": 1, "cases_through": 1})

    assert result.outcome is MarkReadOutcome.REJECTED
    assert [problem.split()[0] for problem in result.problems] == [
        "through",
        "cases_through",
    ]


def test_the_marker_outlives_the_cases_it_was_read_to(rig: CaseRig) -> None:
    _settled(rig)
    mark_read(rig.store, {"cases_through": 1})
    rig.later(KEEP_DAYS)
    # A new case sweeps the expired one away.
    later = _settled(rig)
    assert rig.count() == 1

    assert (
        mark_read(rig.store, {"cases_through": 1}).outcome is MarkReadOutcome.UNCHANGED
    )
    assert _numbers(_listed(rig)) == [(later, 2)]


def test_a_view_is_made_of_a_decided_case_only(rig: CaseRig) -> None:
    case, _ = rig.open_judged()

    with pytest.raises(ValueError, match="never settled"):
        DecidedCase.from_case(rig.case(case), None, ())
