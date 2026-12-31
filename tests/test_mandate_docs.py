"""The documents of ``carry_on``, ``carry_stop`` and ``list mandates`` name every field,
value, code and limit (slice 325)."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pytest

from amoeba.operations.mandate_models import (
    END_YOUR_TURN,
    SAID_MAX,
    CarryOnOutcome,
    CarryOnRejection,
    CarryOnRequest,
    CarryOnResult,
    CarryStopOutcome,
    CarryStopRejection,
    CarryStopResult,
    MandateHoldView,
    MandateStepView,
    MandatesView,
    MandateView,
)
from amoeba.operations.mandate_parts import (
    CONDITION_MAX_CHARS,
    CONDITIONS_MAX,
    STOPS_MAX,
    MandateParts,
    StopPart,
)
from amoeba.store.mandate_values import (
    HoldReason,
    MandateEnd,
    MandateState,
    StepPhase,
    StepState,
    WorkOrder,
)

CLI_CONTRACT = Path(__file__).parents[1] / "docs" / "cli-contract.md"


def _between(start: str, end: str) -> str:
    text = CLI_CONTRACT.read_text(encoding="utf-8")
    return " ".join(text.split(start, 1)[1].split(end, 1)[0].split())


CARRY_ON = _between("## `amoeba carry-on ", "\n## ")
CARRY_STOP = _between("## `amoeba carry-stop ", "\n## ")
MANDATES = _between("\n**`mandates`** ", "\n`--all` with ")


@pytest.mark.parametrize(
    ("section", "names"),
    [
        (
            CARRY_ON,
            [
                *CarryOnRequest.model_fields,
                *CarryOnResult.model_fields,
                *CarryOnOutcome,
                *CarryOnRejection,
                *WorkOrder,
                *StepPhase,
            ],
        ),
        (
            CARRY_STOP,
            [*CarryStopResult.model_fields, *CarryStopOutcome, *CarryStopRejection],
        ),
        (
            MANDATES,
            [
                *MandateParts.model_fields,
                *StopPart.model_fields,
                *MandateHoldView.model_fields,
                *MandateStepView.model_fields,
                *MandateState,
                *HoldReason,
                *MandateEnd,
                *StepState,
            ],
        ),
    ],
    ids=["carry-on", "carry-stop", "list mandates"],
)
def test_a_section_names_every_field_value_and_code(
    section: str, names: Iterable[str]
) -> None:
    missing = [str(name) for name in names if f"`{name}`" not in section]

    assert not missing


def test_the_shape_of_the_list_has_every_field_in_order() -> None:
    shape = MANDATES.split("}]}")[0]
    named = shape.replace("{", " ").replace("[", " ").replace(":", " ").split()
    fields = [name.strip(",`") for name in named]

    whole = [*MandatesView.model_fields, *MandateView.model_fields]
    assert [name for name in fields if name in whole] == whole


def test_the_limits_and_the_agents_next_step_are_stated() -> None:
    assert f"1 to {SAID_MAX} numbers" in CARRY_ON
    assert f"At most {STOPS_MAX}" in CARRY_ON
    assert f"at most {CONDITIONS_MAX} of {CONDITION_MAX_CHARS} characters" in CARRY_ON
    assert END_YOUR_TURN in CARRY_ON
