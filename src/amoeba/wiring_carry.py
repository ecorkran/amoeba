"""Placing ``carry_on`` (slice 325, D2): it runs on this machine and calls the hub's
steps, or the local ones, as ``handle_pause`` does. So it is not a served operation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from amoeba.config.user_config import UserConfig
from amoeba.operations.carry_on import PLAN_SECONDS, CarryEdges, carry_on
from amoeba.operations.deps import Deps
from amoeba.operations.mandate_models import CarryOnResult
from amoeba.operations.names import Door
from amoeba.operations.store_steps import Steps
from amoeba.upstream.context_forge.project_of import CF_GET_TIMEOUT_SECONDS
from amoeba.wire.times import CALL_BOUND_SECONDS

#: ``mandate_terms`` and ``mandate_give``.
_STEP_CALLS: Final = 2


def place_carry_on(
    steps: Steps, document: object, directory: Path | None, door: Door, deps: Deps
) -> CarryOnResult:
    """``carry_on`` in the caller's ``directory``.

    Raises:
        ValueError: No directory was given.
        OPERATIONAL_ERRORS: As ``carry_on`` raises them.
    """
    if directory is None:
        raise ValueError("carry_on needs the caller's directory")
    edges = CarryEdges(cf_run=deps.cf_run, git_run=deps.git_run)
    return carry_on(steps, document, directory, edges, door)


def carry_on_bound_seconds(config: UserConfig) -> float:
    """The longest a ``carry_on`` can take on a joined machine, which is longer than on
    one with a store of its own: the project's ``cf`` call, the plan, the reading of the
    user's words, and the two calls to the hub with their retries."""
    return (
        CF_GET_TIMEOUT_SECONDS
        + PLAN_SECONDS
        + config.judge_turn_seconds
        + _STEP_CALLS * CALL_BOUND_SECONDS
    )
