"""``carry_stop`` (slice 325, D3): from each door, in each state of a mandate."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from amoeba.operations.carry_stop import carry_stop
from amoeba.operations.mandate_models import (
    CarryStopOutcome,
    CarryStopRejection,
    CarryStopResult,
)
from amoeba.operations.steps.models_mandates import NextOutcome
from amoeba.store.case_values import CaseClosedReason, CaseState
from amoeba.store.mandate_values import MandateEnd, MandateState, StepState
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from operations.mandate_looks import PLAN, run
from operations.mandate_rig import MandateRig
from operations.message_support import open_message_store


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    yield from open_message_store(tmp_path)


@pytest.fixture
def rig(store: Store) -> MandateRig:
    rig = MandateRig(store)
    rig.beat()
    return rig


def _stop(
    rig: MandateRig, document: object = None, via: Door = Door.CLI
) -> CarryStopResult:
    asked = {"mandate": 1} if document is None else document
    return carry_stop(rig.store, rig.config, asked, now=rig.now, via=via)


@pytest.mark.parametrize("via", list(Door))
def test_a_mandate_is_stopped_from_every_door(rig: MandateRig, via: Door) -> None:
    rig.given()

    result = _stop(rig, via=via)

    assert (result.outcome, result.run) == (CarryStopOutcome.STOPPED, None)
    assert result.mandate is not None
    assert (result.mandate.state, result.mandate.end_reason) == (
        MandateState.ENDED,
        MandateEnd.WITHDRAWN,
    )
    assert result.mandate.ended_via is via


def test_the_run_under_way_is_named_and_nothing_more_is_claimed(
    rig: MandateRig,
) -> None:
    """He withdraws while the run goes."""
    rig.given()
    looked = rig.look()
    step = rig.step()

    result = _stop(rig)

    assert result.run == step.run_id
    assert [each.state for each in rig.steps()] == [StepState.LEFT]
    after = rig.next(looked=looked, runs=[run(step.run_id)])
    assert after.outcome is NextOutcome.NOTHING
    assert len(rig.steps()) == 1


def test_a_held_mandate_closes_its_question_with_it(rig: MandateRig) -> None:
    rig.given(parts={"stops": [{"slice": PLAN.slices[0].number}]})
    held = rig.next().mandate
    assert held is not None
    assert held.hold is not None

    result = _stop(rig)

    assert result.outcome is CarryStopOutcome.STOPPED
    case = rig.case(held.hold.case)
    assert (case.status.state, case.status.closed_reason) == (
        CaseState.CLOSED,
        CaseClosedReason.MOVED_ON,
    )


def test_one_that_has_ended_is_unchanged(rig: MandateRig) -> None:
    rig.given()
    rig.step()
    first = _stop(rig, via=Door.PAGE)

    again = _stop(rig)

    assert again.outcome is CarryStopOutcome.UNCHANGED
    assert (again.mandate, again.run) == (first.mandate, first.run)


def test_one_whose_time_was_over_ended_by_that(rig: MandateRig) -> None:
    given = rig.given()
    rig.now = given.closes_at

    result = _stop(rig)

    assert result.outcome is CarryStopOutcome.UNCHANGED
    assert result.mandate is not None
    assert result.mandate.end_reason is MandateEnd.AGED


def test_no_mandate_with_the_number_is_refused(rig: MandateRig) -> None:
    result = _stop(rig, {"mandate": 7})

    assert result.rejection is CarryStopRejection.NO_SUCH_MANDATE
    assert "7" in result.problems[0]


@pytest.mark.parametrize(
    "document",
    [{}, {"mandate": 0}, {"mandate": "1"}, {"mandate": 2**63}, {"mandate": 1, "x": 1}],
)
def test_what_names_no_mandate_is_malformed(
    rig: MandateRig, document: dict[str, Any]
) -> None:
    result = _stop(rig, document)

    assert result.rejection is CarryStopRejection.MALFORMED
    assert result.problems
