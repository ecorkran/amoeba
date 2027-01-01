"""The command of a mandate's step (slice 325, D4 and D6), as the session runs it."""

from __future__ import annotations

import shlex
from typing import Final

from amoeba.operations.steps.models_mandates import StepToDo
from amoeba.store.mandate_values import StepPhase
from amoeba.upstream.squadron.launch import TARGET_PARAM_KEY, build_argv
from amoeba.upstream.squadron.resume_argv import resume_argv

#: The pipeline that runs each phase of one slice. ``P6`` ends with the merge, and a
#: project's own of that name takes the place of Squadron's.
PIPELINES: Final = {
    StepPhase.DESIGN: "P4",
    StepPhase.TASKS: "P5",
    StepPhase.BUILD: "P6",
}
#: Has ``sq run`` start the run in a process of its own and return.
BACKGROUND_FLAG: Final = "--background"


def step_command(step: StepToDo) -> str:
    """The command that starts or resumes the step's run, quoted for a shell."""
    argv = (
        resume_argv(step.run_id, None)
        if step.resumes
        else build_argv(
            PIPELINES[step.phase], step.run_id, {TARGET_PARAM_KEY: str(step.slice)}
        )
    )
    return shlex.join([*argv, BACKGROUND_FLAG])
