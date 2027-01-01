"""The reading of a mandate's plan at the end of a turn (slice 325, D5). Client-part
code: it runs ``cf``, ``git`` and ``sq``, in the checkout that the mandate names.
"""

from __future__ import annotations

import time
from functools import partial
from pathlib import Path

from amoeba.operations.mandate_models import MandateView
from amoeba.operations.mandate_plan import PlanReport, Unread, UnreadPart
from amoeba.operations.plan_gather import gather_plan
from amoeba.operations.plan_reads import PlanReads
from amoeba.upstream.bounded_text import cut_to_bound
from amoeba.upstream.context_forge.cli_call import CfCallFailed, CfRun
from amoeba.upstream.context_forge.project_of import (
    CFProject,
    CFProjectNotFound,
    project_of,
)
from amoeba.upstream.squadron.run_list import list_runs


def read_plan(mandate: MandateView, seconds: float, run: CfRun) -> PlanReport:
    """The report on the mandate's initiative, read within ``seconds`` with the runs of
    the initiative and that of the step claimed last."""
    started = time.monotonic()
    initiative = mandate.parts.initiative
    checkout = Path(mandate.directory)
    project = _project_there(checkout, seconds, run)
    if not isinstance(project, CFProject):
        detail = (
            project.detail
            if isinstance(project, CfCallFailed)
            else f"{checkout} is no Context Forge project: {project.message}"
        )
        unread = Unread(part=UnreadPart.PLAN, detail=cut_to_bound(detail))
        return PlanReport(initiative=initiative, unread=(unread,))
    reads = PlanReads(
        checkout=checkout,
        cf_project_id=project.id,
        cf_run=run,
        git_run=run,
        read_runs=partial(list_runs, run=run),
        clock=time.monotonic,
        seconds=max(0.0, seconds - (time.monotonic() - started)),
    )
    return gather_plan(reads, initiative, mandate.step and mandate.step.run_id)


def _project_there(
    checkout: Path, seconds: float, run: CfRun
) -> CFProject | CFProjectNotFound | CfCallFailed:
    """The checkout's project, at the second try if ``cf`` failed the first time."""
    ends = time.monotonic() + seconds
    found = project_of(directory=checkout, run=run, timeout_seconds=seconds)
    left = ends - time.monotonic()
    if not isinstance(found, CfCallFailed) or left <= 0:
        return found
    return project_of(directory=checkout, run=run, timeout_seconds=left)
