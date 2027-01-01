"""What a mandate allows: the one step it is on (slice 325, D10)."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest

from amoeba.operations.grants import MISSING_TEXTS, Missing
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.judge_input import JudgeInput
from amoeba.operations.shown_mandate import (
    MANDATE_SECTION,
    ShownMandate,
    shown_mandate,
)
from amoeba.operations.stand_in_check import check_prompt
from amoeba.operations.stand_in_judge import prompt_of
from amoeba.operations.steps.models_cases import CaseSettleOutcome
from amoeba.store.case_values import BasisKind
from amoeba.store.cases import CaseBasis
from amoeba.store.mandate_ends import end
from amoeba.store.mandate_steps import claim_step, end_claimed_step
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepPhase,
    StepState,
)
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from operations.case_steps_support import (
    check_document,
    order_document,
    source_document,
)
from operations.check_support import on_step, shown
from operations.mandate_holds import hold_it
from operations.mandate_rig import HE_SAID, MandateRig
from operations.message_support import open_message_store
from operations.plan_reports import broken_down, designed, plan_of, untouched

SETTLED, FOR_PM = CaseSettleOutcome.SETTLED, CaseSettleOutcome.FOR_PM
MERGE, START = GuardedAction.MERGE, GuardedAction.START_WORK
TO_BUILD = plan_of(broken_down(100), untouched(101))


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> MandateRig:
    rig = MandateRig(store)
    rig.beat()
    return rig


# --- what an order is on -------------------------------------------------------------


@pytest.mark.parametrize(
    ("on", "covered"),
    [
        ("the slice's branch", True),
        ("slice 101", True),
        ("101-slice.count-down into main", True),
        ("the merge of 101 for initiative 100", True),
        ("run amoeba-m3-101-build-2-530738", True),
        ("slice 101, pull request #412", True),
        ("slice 101 (PR 412, issue 977)", True),
        ("slice 101's 24 tasks, run-20261231-p6-60840261", True),
        ("slice 102", False),
        ("102-slice.start-again into main", False),
        ("slices 101 and 102", False),
        ("the design of 340.", False),
    ],
)
def test_an_order_that_names_another_slice_is_not_for_its_step(
    on: str, covered: bool
) -> None:
    mandate = on_step(101, StepPhase.BUILD)

    assert mandate.covers(MERGE, on) is covered
    assert mandate.covers(START, on) is covered


@pytest.mark.parametrize("phase", StepPhase)
def test_a_merge_ends_a_build_alone(phase: StepPhase) -> None:
    mandate = on_step(101, phase)

    assert mandate.covers(MERGE, "slice 101") is (phase is StepPhase.BUILD)
    assert mandate.covers(START, "slice 101")


# --- what the two models are shown ---------------------------------------------------


def _prompts(mandate: ShownMandate | None) -> tuple[str, str]:
    """The judge's and the check's."""
    known = JudgeInput(
        cwd="/repo",
        message="Shall I go on?",
        requests=(HE_SAID,),
        said_numbers=(1,),
        answered=None,
        dialogs="",
        said_shown=(),
        standing=(),
        rules="",
        memory="",
        decided=(),
        mandate=mandate,
    )
    check = check_prompt(shown(HE_SAID, mandate=mandate), "Go on.", {}, ())
    return prompt_of(known), check


def test_both_are_shown_the_mandate_and_its_one_step() -> None:
    for prompt in _prompts(on_step(101, StepPhase.BUILD)):
        assert (
            f"{MANDATE_SECTION}\n"
            "[mandate 3] initiative 100: each slice end to end, to the last merge\n"
            "The step it is on: build of 101\n"
            "The user:\nCarry on with 100, each slice end to end.\n\n"
        ) in prompt
        assert "allows no other step" in prompt
        assert "{{" not in prompt

    for prompt in _prompts(on_step(None)):
        assert "The step it is on: no step now\n" in prompt


def test_each_is_told_what_is_its_own_part() -> None:
    judge, check = _prompts(on_step(101))

    assert "Never tell the agent to start, or to go on with, another step" in judge
    assert "Never tell the agent to start, or to go on with" not in check
    assert "by the name above its text" in check
    assert "by the name above its text" not in judge


def test_the_mandates_part_is_all_that_it_adds() -> None:
    """Taken out, the prompt is the one of a session with no mandate."""
    with_one, without = _prompts(on_step(101)), _prompts(None)

    for prompt, plain in zip(with_one, without, strict=True):
        start = prompt.index("\n## The initiative that this session carries on with")
        end = prompt.index("\n\n", prompt.index(MANDATE_SECTION)) + 2
        assert prompt[:start] + prompt[end:] == plain
        assert "mandate" not in plain


def test_one_that_is_held_or_has_ended_is_not_shown(rig: MandateRig) -> None:
    standing = rig.given()
    assert shown_mandate(standing) is not None
    assert shown_mandate(None) is None
    for state in (MandateState.HELD, MandateState.ENDED):
        assert shown_mandate(standing.model_copy(update={"state": state})) is None


# --- on the hub ----------------------------------------------------------------------


@dataclass(frozen=True)
class _Order:
    action: GuardedAction = MERGE
    on: str = "slice 100 into main"
    mandate: int = 1
    words: str = HE_SAID


def _settled(
    rig: MandateRig, order: _Order, case: int | None = None, **changed: Any
) -> tuple[int, CaseSettleOutcome]:
    """What comes of a decision with this order, of a case that was opened now unless
    its number is given."""
    if case is None:
        rig.later(timedelta(seconds=1))
        case, _ = rig.open_judged()
    source = source_document("mandate", order.words, number=order.mandate)
    document = check_document(
        order_document(order.action.value, source, on=order.on), **changed
    )
    return case, rig.settle(case, check=document)


def _why(rig: MandateRig, case: int) -> str:
    detail = rig.case(case).detail
    assert detail is not None
    return detail


@pytest.mark.parametrize("order", [_Order(), _Order(START, "the build of 100")])
def test_the_step_it_is_on_is_allowed_and_the_mandate_is_the_basis(
    rig: MandateRig, order: _Order
) -> None:
    mandate = rig.given()
    rig.step(TO_BUILD)

    case, outcome = _settled(rig, order)

    assert outcome is SETTLED
    [stored] = rig.orders(case)
    assert stored.grant is not None
    assert (stored.grant.kind, stored.grant.number) == ("mandate", 1)
    assert rig.case(case).based_on == (
        CaseBasis(BasisKind.MANDATE, 1, mandate.given_at, HE_SAID, None),
    )


@pytest.mark.parametrize(
    ("order", "missing"),
    [
        (_Order(on="slice 101 into main"), Missing.NOT_ITS_STEP),
        (_Order(START, "the design of 101"), Missing.NOT_ITS_STEP),
        (_Order(GuardedAction.RELEASE, "0.9.0"), Missing.NOT_ENOUGH),
        (_Order(mandate=2), Missing.MANDATE_OVER),
        (_Order(words="merge 100 now"), Missing.NO_SOURCE),
    ],
)
def test_anything_else_is_withheld(
    rig: MandateRig, order: _Order, missing: Missing
) -> None:
    rig.given()
    rig.step(TO_BUILD)

    case, outcome = _settled(rig, order)

    assert outcome is FOR_PM
    assert _why(rig, case).endswith(MISSING_TEXTS[missing])


def test_a_merge_waits_for_the_build(rig: MandateRig) -> None:
    rig.given()
    rig.step(plan_of(designed(100), untouched(101)))

    case, _ = _settled(rig, _Order())

    assert _why(rig, case).endswith(MISSING_TEXTS[Missing.NOT_ITS_STEP])


def test_between_two_steps_it_allows_nothing(rig: MandateRig) -> None:
    rig.given()

    case, _ = _settled(rig, _Order(START, "the design of 100"))

    assert _why(rig, case).endswith(MISSING_TEXTS[Missing.NOT_ITS_STEP])


def test_a_step_that_was_claimed_after_the_question_is_not_the_one_shown(
    rig: MandateRig,
) -> None:
    rig.given()
    rig.step(TO_BUILD)
    rig.later(timedelta(seconds=1))
    case, _ = rig.open_judged()
    rig.later(timedelta(seconds=1))
    _next_step(rig)

    _, outcome = _settled(rig, _Order(START, "the next build"), case)

    assert outcome is FOR_PM
    assert _why(rig, case).endswith(MISSING_TEXTS[Missing.NOT_ITS_STEP])


def _next_step(rig: MandateRig) -> None:
    """As another end of the session's turn claims it."""
    with rig.store.write() as transaction:
        end_claimed_step(transaction, 1, StepState.DONE, rig.now)
        claim_step(transaction, 1, 101, StepPhase.BUILD, rig.now, run_id=None)


def test_a_stop_of_his_beats_it(rig: MandateRig) -> None:
    rig.given()
    rig.step(TO_BUILD)

    case, outcome = _settled(rig, _Order(), stopped=True)

    assert outcome is FOR_PM
    assert _why(rig, case).endswith(MISSING_TEXTS[Missing.STOPPED])


@pytest.mark.parametrize("way", ["held", "stopped", "another's"])
def test_a_mandate_that_does_not_stand_here_allows_nothing(
    rig: MandateRig, way: str
) -> None:
    rig.given()
    rig.step(TO_BUILD)
    rig.later(timedelta(seconds=1))
    case, _ = rig.open_judged()
    if way == "held":
        hold_it(rig, HoldReason.NOT_MOVED)
    elif way == "stopped":
        mandate, withdrawn = rig.mandate(), MandateEnd.WITHDRAWN
        with rig.store.write() as transaction:
            end(transaction, mandate, withdrawn, rig.now, door=Door.CLI)
    else:
        with rig.store.write() as transaction:
            transaction.execute("UPDATE mandates SET conversation_id = 'another'")

    _, outcome = _settled(rig, _Order(), case)

    assert outcome is FOR_PM
    assert _why(rig, case).endswith(MISSING_TEXTS[Missing.MANDATE_OVER])
