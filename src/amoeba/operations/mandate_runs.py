"""How the runs of an initiative stand, for what happens next with a mandate (slice 325,
D5, rows 6 and 7)."""

from __future__ import annotations

from amoeba.operations.mandate_outcomes import Look
from amoeba.operations.mandate_plan import PlanRun
from amoeba.operations.runs_document import PAUSED_STATUS
from amoeba.store.mandate_rows import Mandate
from amoeba.store.mandate_values import StepState
from amoeba.store.sql_machine_runs import LIVE, RUNNING_STATUS
from amoeba.upstream.squadron.checkpoint_kind import CheckpointKind


def goes(run: PlanRun) -> bool:
    """It works, or waits for an answer to its agent's question, which resumes it."""
    if run.status == RUNNING_STATUS:
        return run.liveness in (None, LIVE)
    return run.status == PAUSED_STATUS and run.pause == CheckpointKind.AGENT_QUESTION


def stuck_runs(look: Look) -> tuple[PlanRun, ...]:
    """The runs that are paused or have lost their process, without those that did a
    step of this mandate: what they left over is no part of it."""
    did = {step.run_id for step in look.steps if step.state is StepState.DONE}
    return tuple(
        run
        for run in look.plan.runs
        if run.status in (PAUSED_STATUS, RUNNING_STATUS)
        and not goes(run)
        and run.run_id not in did
    )


def holds_yet(look: Look, mandate: Mandate) -> bool:
    """Whether the run of the last hold is still as it was then."""
    return any(run.run_id == mandate.hold_run for run in stuck_runs(look))
