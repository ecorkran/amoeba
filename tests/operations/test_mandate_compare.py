"""What was recorded against what the user said (slice 325, D2, steps 4 and 5)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from amoeba.operations.check_input import TypedWords
from amoeba.operations.mandate_compare import (
    Difference,
    DifferenceKind,
    differences,
    order_matters,
)
from amoeba.operations.mandate_orders import OrderRead, StopRead
from amoeba.operations.mandate_parts import MandateParts, StopPart
from amoeba.operations.mandate_plan import PlanReport, Step, steps_left
from amoeba.store.mandate_values import StepPhase, WorkOrder
from operations.plan_reports import designed, finished, plan_of, untouched

DESIGN, TASKS, BUILD = StepPhase
SLICES, PHASES = WorkOrder
PLAN = plan_of(untouched(100), untouched(101), untouched(102))
CONDITION = "not if a design gets over 600 lines"
SAID = [
    TypedWords(12, datetime(2026, 12, 31, tzinfo=UTC), "What of 100?", None, cut=False)
]


def _parts(**changed: object) -> MandateParts:
    return MandateParts(initiative=100, order=SLICES).model_copy(update=changed)


def _read(**changed: object) -> OrderRead:
    return OrderRead(**{"orders_it": True, **changed})  # type: ignore[arg-type]


def _left(parts: MandateParts, plan: PlanReport = PLAN) -> tuple[Step, ...]:
    return steps_left(
        plan, order=parts.order, through=parts.through, last_slice=parts.last_slice
    )


def _found(
    read: OrderRead, parts: MandateParts, plan: PlanReport = PLAN
) -> tuple[Difference, ...]:
    return differences(read, parts, _left(parts, plan), SAID)


@pytest.mark.parametrize(
    ("read", "parts"),
    [
        (_read(), _parts()),
        (_read(order=SLICES), _parts()),
        # More stops, and less far, than they said.
        (_read(), _parts(stops=(StopPart(slice=101),), conditions=(CONDITION,))),
        (_read(), _parts(through=DESIGN, last_slice=101)),
        (_read(through=TASKS, last_slice=102), _parts(through=TASKS, last_slice=101)),
        (_read(first_slice=100), _parts()),
        (
            _read(stops=(StopRead("s", 102), StopRead("b", 101, BUILD))),
            _parts(stops=(StopPart(slice=102), StopPart(slice=101, phase=BUILD))),
        ),
    ],
)
def test_what_they_said_or_less_is_kept(read: OrderRead, parts: MandateParts) -> None:
    assert _found(read, parts) == ()


def test_words_that_order_nothing_are_quoted_whole() -> None:
    """And nothing else is said of them."""
    read = _read(orders_it=False, stops=(StopRead("before 102", 102),))

    assert _found(read, _parts()) == (
        Difference(
            DifferenceKind.NOT_ORDERED,
            "they do not order that initiative 100 is carried on",
            "What of 100?",
        ),
    )


def test_another_order_is_a_difference() -> None:
    read = _read(order=PHASES, order_words="all designs first")

    assert _found(read, _parts()) == (
        Difference(
            DifferenceKind.ORDER,
            "the order is all designs, then all task breakdowns, then all builds",
            "all designs first",
        ),
    )


@pytest.mark.parametrize(
    ("parts", "plan"),
    [
        (_parts(through=DESIGN), PLAN),
        (_parts(last_slice=100), PLAN),
        (_parts(), plan_of(finished(100), designed(101))),
    ],
)
def test_the_order_does_not_matter_for_designs_or_one_slice(
    parts: MandateParts, plan: PlanReport
) -> None:
    assert not order_matters(_left(parts, plan), parts.through)
    assert _found(_read(order=PHASES, order_words="x"), parts, plan) == ()


def test_the_order_matters_for_two_slices_with_more_than_a_design() -> None:
    parts = _parts(through=TASKS)

    assert order_matters(_left(parts), parts.through)


@pytest.mark.parametrize(
    ("read", "parts", "says"),
    [
        (
            {"through": TASKS},
            _parts(),
            "the design and task breakdown of each slice, to the last task breakdown",
        ),
        (
            {"last_slice": 101},
            _parts(),
            "each slice end to end, to the merge of 101",
        ),
        (
            {"last_slice": 101},
            _parts(last_slice=102),
            "each slice end to end, to the merge of 101",
        ),
        (
            {"through": DESIGN, "last_slice": 101},
            _parts(order=PHASES),
            "all designs, to the design of 101",
        ),
    ],
)
def test_going_further_than_they_said_is_a_difference(
    read: dict[str, object], parts: MandateParts, says: str
) -> None:
    words = "that far and no further"

    assert _found(_read(**read, extent_words=words), parts) == (
        Difference(DifferenceKind.EXTENT, f"it goes as far as this: {says}", words),
    )


def test_do_the_designs_of_two_slices() -> None:
    """As he says it, with a slice before them that is not done, and once it is."""
    read = _read(
        through=DESIGN,
        first_slice=101,
        last_slice=102,
        extent_words="Do the designs of 101 and 102",
    )
    parts = _parts(through=DESIGN, last_slice=102)

    [found] = _found(read, parts)

    assert found.kind is DifferenceKind.EXTENT
    assert found.says == "it begins at 101, and 100 would be done before that"
    later = plan_of(designed(100), untouched(101), untouched(102))
    assert _found(read, parts, later) == ()


@pytest.mark.parametrize(
    ("stop", "stops", "says"),
    [
        (StopRead("w", 102), (), "102"),
        (StopRead("w", 102), (StopPart(slice=101),), "102"),
        (StopRead("w", 102, TASKS), (), "the task breakdown of 102"),
        # Once that one is passed, nothing would stop before the build.
        (StopRead("w", 102, BUILD), (StopPart(slice=102),), "the build of 102"),
    ],
)
def test_a_stop_that_is_left_out_is_a_difference(
    stop: StopRead, stops: tuple[StopPart, ...], says: str
) -> None:
    assert _found(_read(stops=(stop,)), _parts(stops=stops)) == (
        Difference(DifferenceKind.STOP, f"it stops before {says}", "w"),
    )


@pytest.mark.parametrize(
    "parts", [_parts(last_slice=101), _parts(through=TASKS, last_slice=102)]
)
def test_a_stop_that_is_never_reached_need_not_be_recorded(
    parts: MandateParts,
) -> None:
    assert _found(_read(stops=(StopRead("w", 102, BUILD),)), parts) == ()


@pytest.mark.parametrize(
    "recorded",
    [
        CONDITION,
        "Not if a design gets over 600 lines!",
        f"and {CONDITION}, please",
        "if a design gets over 600 lines",
    ],
)
def test_a_condition_may_be_copied_a_little_longer_or_shorter(recorded: str) -> None:
    read = _read(stops=(StopRead(CONDITION),))

    assert _found(read, _parts(conditions=(recorded,))) == ()


@pytest.mark.parametrize("conditions", [(), ("ask at five",), ("600 lines",)])
def test_a_passage_with_no_slice_that_is_no_condition_is_a_difference(
    conditions: tuple[str, ...],
) -> None:
    """Though a stop at some slice was recorded."""
    parts = _parts(conditions=conditions, stops=(StopPart(slice=102),))

    assert _found(_read(stops=(StopRead(CONDITION),)), parts) == (
        Difference(
            DifferenceKind.CONDITION, "they name something to stop at", CONDITION
        ),
    )


def test_every_difference_is_told() -> None:
    read = _read(
        order=PHASES,
        last_slice=101,
        stops=(StopRead("a", 101), StopRead("b")),
    )

    assert [one.kind for one in _found(read, _parts())] == [
        DifferenceKind.ORDER,
        DifferenceKind.EXTENT,
        DifferenceKind.STOP,
        DifferenceKind.CONDITION,
    ]
