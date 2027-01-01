"""``carry_on``: record that the user told a session to carry on with an initiative
(slice 325, D2). Client-part code: it runs ``cf``, ``git`` and ``claude``.

The machine reads the plan, the hub gives the user's words, a model reads those by
itself, and code compares what it read with what the agent recorded. What needs no model
is refused before one is asked, and nothing is written until all of it agrees.
"""

from __future__ import annotations

import subprocess
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from pydantic import ValidationError

from amoeba.operations.check_input import TypedWords
from amoeba.operations.here import gather_caller
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.mandate_compare import Difference, differences, order_matters
from amoeba.operations.mandate_models import (
    END_YOUR_TURN,
    CarryOnOutcome,
    CarryOnRejection,
    CarryOnRequest,
    CarryOnResult,
    MandateView,
)
from amoeba.operations.mandate_parts import MandateParts
from amoeba.operations.mandate_plan import (
    NoPlan,
    PlanReport,
    Step,
    not_in_plan,
    steps_left,
)
from amoeba.operations.mandate_texts import ORDER_QUESTION, joined, quoted
from amoeba.operations.mandate_words import WordsLimits, read_order
from amoeba.operations.plan_gather import gather_plan
from amoeba.operations.plan_reads import PlanReads
from amoeba.operations.reject_codes import validation_problems
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS
from amoeba.operations.stand_in import StandInError
from amoeba.operations.steps.models_mandates import (
    MANDATE_GIVE,
    MANDATE_TERMS,
    MandateGiveRequest,
    MandateRefused,
    MandateTerms,
    MandateTermsRequest,
)
from amoeba.operations.store_steps import Steps
from amoeba.store.mandate_rows import MandateStop
from amoeba.store.mandate_values import WorkOrder
from amoeba.store.vocabulary import Door
from amoeba.upstream.context_forge.cli_call import CfRun
from amoeba.upstream.context_forge.target_read import ReadFailure
from amoeba.upstream.squadron.run_list import ListedRun

#: For every read of the plan together, one that failed and is made again included.
PLAN_SECONDS: Final = 60.0


@dataclass(frozen=True)
class CarryEdges:
    """What ``carry_on`` runs on this machine."""

    cf_run: CfRun = subprocess.run
    git_run: CfRun = subprocess.run
    #: A monotonic clock, in seconds.
    clock: Callable[[], float] = time.monotonic


@dataclass(frozen=True)
class _Plan:
    """The initiative as the checkout has it."""

    name: str
    report: PlanReport


@dataclass(frozen=True)
class _Work:
    """What is asked for, held against the plan."""

    parts: MandateParts
    left: tuple[Step, ...]
    #: Whether the user named no order and has to: the one in ``parts`` is a guess.
    order_missing: bool


def carry_on(
    steps: Steps, document: object, directory: Path, edges: CarryEdges, via: Door
) -> CarryOnResult:
    """Give the mandate that ``document`` records, for the member whose checkout
    ``directory`` is in.

    Raises:
        ContextForgeError: ``cf`` could not say which project the directory is in.
        OPERATIONAL_ERRORS: As the hub or the store raises them. Whether the mandate was
            written is then not known, and the same call again is safe.
    """
    try:
        request = CarryOnRequest.model_validate(document)
    except ValidationError as error:
        problems = validation_problems(error)
        return CarryOnResult.rejected(CarryOnRejection.MALFORMED, *problems)
    here = gather_caller(directory, edges.cf_run)
    if isinstance(here, HereNotAProject):
        return CarryOnResult.rejected(CarryOnRejection.NOT_A_MEMBER, here.not_a_project)
    plan = _read_plan(request.initiative, here, directory, edges)
    if isinstance(plan, CarryOnResult):
        return plan
    work = _work(request, plan.report)
    if isinstance(work, CarryOnResult):
        return work
    if work.order_missing:
        return _order_missing("When they did name one, give it as `order`")
    asked = MandateTermsRequest(here=here, parts=work.parts, said=request.said)
    reply = steps.run(MANDATE_TERMS, asked)
    if reply.refused is not None:
        return _refused(reply.refused)
    if reply.given is not None:
        return _unchanged(reply.given)
    if reply.terms is None:
        raise AssertionError("mandate_terms gave nothing")
    refused = _not_as_said(reply.terms, plan.name, work)
    if refused is not None:
        return refused
    given = steps.run(
        MANDATE_GIVE,
        MandateGiveRequest(
            here=here,
            parts=work.parts,
            said=request.said,
            steps_left=len(work.left),
            via=via,
        ),
    )
    if given.refused is not None:
        return _refused(given.refused)
    if given.mandate is None:
        raise AssertionError("mandate_give gave nothing")
    if given.unchanged:
        return _unchanged(given.mandate)
    return CarryOnResult(
        outcome=CarryOnOutcome.GIVEN, mandate=given.mandate, next=END_YOUR_TURN
    )


def _refused(why: MandateRefused) -> CarryOnResult:
    return CarryOnResult.rejected(why.rejection, why.problem)


def _unchanged(mandate: MandateView) -> CarryOnResult:
    return CarryOnResult(outcome=CarryOnOutcome.UNCHANGED, mandate=mandate)


def _order_missing(*more: str) -> CarryOnResult:
    return CarryOnResult.rejected(
        CarryOnRejection.ORDER_MISSING,
        "the user named no order, and it matters here. Ask them this: "
        f'"{ORDER_QUESTION}" Then call again with the number of their answer beside '
        "the first one",
        *more,
    )


# --- The plan ----------------------------------------------------------------------


def _read_plan(
    initiative: int, here: HereCaller, checkout: Path, edges: CarryEdges
) -> _Plan | CarryOnResult:
    """The plan with every slice numbered, or why there is none to carry on with."""
    reads = PlanReads(
        checkout=checkout,
        cf_project_id=here.project_id,
        cf_run=edges.cf_run,
        git_run=edges.git_run,
        read_runs=_no_runs,
        clock=edges.clock,
        seconds=PLAN_SECONDS,
    )
    report = gather_plan(reads, initiative, None)
    if report.unread:
        return _unreadable(report.unread[0].detail)
    if report.no_plan is NoPlan.NO_SLICE_PLAN:
        return CarryOnResult.rejected(
            CarryOnRejection.NO_SLICE_PLAN,
            f"initiative {initiative} has no slice plan yet, so there is no slice to "
            "carry on with",
        )
    known = reads.initiatives()
    if isinstance(known, ReadFailure):
        return _unreadable(known.detail)
    name = next((one.name for one in known if one.index == initiative), None)
    if report.no_plan is NoPlan.NO_SUCH_INITIATIVE or name is None:
        return CarryOnResult.rejected(
            CarryOnRejection.NO_SUCH_INITIATIVE,
            f"this project has no initiative {initiative}; it has "
            f"{joined([str(one.index) for one in known]) or 'none'}",
        )
    if report.unnumbered:
        return CarryOnResult.rejected(
            CarryOnRejection.UNNUMBERED_SLICES,
            f"the slice plan of {initiative} has entries with no number, and no "
            f"pipeline can be started for one: {'; '.join(report.unnumbered)}. Give "
            "each its number in the plan, then call again",
        )
    return _Plan(name=name, report=report)


def _no_runs(*, timeout_seconds: float) -> list[ListedRun]:  # noqa: ARG001
    """The runs, which say nothing about whether the mandate can be given."""
    return []


def _unreadable(detail: str) -> CarryOnResult:
    return CarryOnResult.rejected(CarryOnRejection.PLAN_UNREADABLE, detail)


def _work(request: CarryOnRequest, plan: PlanReport) -> _Work | CarryOnResult:
    """What of the plan the mandate would do, or why it would do nothing."""
    stops = [MandateStop(stop.slice, stop.phase) for stop in request.stops]
    unknown = not_in_plan(plan, stops=stops, last_slice=request.last_slice)
    if unknown:
        there = joined([str(one.number) for one in plan.slices]) or "none"
        return CarryOnResult.rejected(
            CarryOnRejection.NO_SUCH_SLICE,
            f"the slice plan of {plan.initiative} has no "
            f"{joined([str(number) for number in unknown])}; it has {there}",
        )
    # Whatever the order, the same steps are left. It is `slices` when it is not named
    # and does not matter.
    order = request.order or WorkOrder.SLICES
    left = steps_left(
        plan, order=order, through=request.through, last_slice=request.last_slice
    )
    if not left:
        return CarryOnResult.rejected(
            CarryOnRejection.NOTHING_LEFT,
            f"nothing is left to do of {plan.initiative} within that extent",
        )
    return _Work(
        parts=request.parts(order),
        left=left,
        order_missing=request.order is None and order_matters(left, request.through),
    )


# --- The user's words --------------------------------------------------------------


def _not_as_said(terms: MandateTerms, name: str, work: _Work) -> CarryOnResult | None:
    """Why the user's words do not give this mandate, as a model reads them and code
    compares; ``None`` when they do."""
    typed = tuple(
        TypedWords(
            number=record.id,
            written_at=record.written_at,
            text=record.text,
            question=record.question,
            cut=record.text_cut,
        )
        for record in terms.records
    )
    cut = [str(record.id) for record in terms.records if record.text_cut]
    if cut:
        return _only_a_part(cut)
    limits = WordsLimits(
        model=terms.limits.model,
        seconds=terms.limits.seconds,
        max_cost_usd=terms.limits.max_cost_usd,
    )
    try:
        read = read_order(work.parts.initiative, name, typed, limits)
    except StandInError as error:
        return CarryOnResult.rejected(
            CarryOnRejection.CHECK_FAILED,
            f"the user's words could not be read, and nothing was recorded: {error}. "
            "Call again",
        )
    found = differences(read, work.parts, work.left, typed)
    if found:
        return _not_what_was_said(found)
    if read.order is None and order_matters(work.left, work.parts.through):
        return _order_missing()
    return None


def _only_a_part(numbers: list[str]) -> CarryOnResult:
    """No model is asked: the same records are as short of words at every call."""
    return CarryOnResult.rejected(
        CarryOnRejection.CHECK_FAILED,
        f"only the start of what the user wrote is recorded ({joined(numbers)}), and a "
        "place to stop may be in the rest, so nothing was recorded. The same call "
        "fails again: ask them to say it in a message of at most "
        f"{SAID_TEXT_MAX_CHARS} characters, and give the number of that one instead",
    )


def _not_what_was_said(found: Sequence[Difference]) -> CarryOnResult:
    return CarryOnResult.rejected(
        CarryOnRejection.NOT_WHAT_WAS_SAID,
        *(f"by the user's words {one.says}: {quoted(one.words)}" for one in found),
    )
