"""``carry_stop``: end a mandate, from any door (slice 325, D3).

Stopping is always safe, so it needs no record of the user's words. The run under way is
Squadron's and goes on; the result names it.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import ValidationError

from amoeba.config.user_config import UserConfig
from amoeba.operations.mandate_models import (
    CarryStopOutcome,
    CarryStopRejection,
    CarryStopRequest,
    CarryStopResult,
    MandateView,
)
from amoeba.operations.mandate_view import mandate_view
from amoeba.operations.reject_codes import validation_problems
from amoeba.operations.sweep_times import sweep_times
from amoeba.store.case_sweep import sweep_cases
from amoeba.store.mandate_ends import end
from amoeba.store.mandate_rows import Mandate
from amoeba.store.mandate_values import MandateEnd, MandateState, StepState
from amoeba.store.mandates import get_mandate
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door


def carry_stop(
    store: Store, config: UserConfig, document: object, *, now: datetime, via: Door
) -> CarryStopResult:
    """End the mandate that ``document`` names as withdrawn.

    Raises:
        StoreError: The store cannot be used; nothing was written.
    """
    try:
        request = CarryStopRequest.model_validate(document)
    except ValidationError as error:
        problems = validation_problems(error)
        return CarryStopResult.rejected(CarryStopRejection.MALFORMED, *problems)
    with store.write() as transaction:
        # First, so that one whose time was over is shown as that and not as stopped.
        sweep_cases(transaction, now, sweep_times(config))
        found = get_mandate(transaction, request.mandate)
        if found is None:
            return CarryStopResult.rejected(
                CarryStopRejection.NO_SUCH_MANDATE,
                f"there is no mandate {request.mandate}, or it ended more than "
                f"{config.case_keep_days} days ago",
            )
        goes_on = found.state is not MandateState.ENDED
        if goes_on:
            end(transaction, found, MandateEnd.WITHDRAWN, now, door=via)
        shown = mandate_view(
            transaction,
            _again(get_mandate(transaction, request.mandate)),
            now,
            config.session_stale_seconds,
        )
    return CarryStopResult(
        outcome=CarryStopOutcome.STOPPED if goes_on else CarryStopOutcome.UNCHANGED,
        mandate=shown,
        run=_left_run(shown),
    )


def _again(mandate: Mandate | None) -> Mandate:
    if mandate is None:
        raise AssertionError("the mandate just read is not there")
    return mandate


def _left_run(mandate: MandateView) -> str | None:
    step = mandate.step
    return None if step is None or step.state is not StepState.LEFT else step.run_id
