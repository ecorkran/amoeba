"""Results of the pause paths: skipped, waiting, superseded, resumed (slice 223).

``finish`` turns a settle into a ``HandlePauseResult``, resuming the run only for an
``answered`` question; ``resume_answer`` is the one place a recorded answer is handed
back and reported; ``skipped`` is a call that left the pause alone. ``PauseTarget`` is
the pause a call is handling, shared by the claim and existing-row paths.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from amoeba.operations.answering_settle import (
    SettleResult,
    Superseded,
    Waiting,
)
from amoeba.operations.deps import Deps
from amoeba.operations.pause_models import (
    HandlePauseOutcome,
    HandlePauseResult,
    ResumeResult,
    SkipReason,
)
from amoeba.operations.resume import resume
from amoeba.operations.steps.models import RESUME_CLAIM, ResumeClaimRequest
from amoeba.operations.store_steps import Steps
from amoeba.store.answer_values import DeclineReason
from amoeba.store.models import Member, QuestionKey
from amoeba.store.vocabulary import ResumeOutcome
from amoeba.upstream.squadron.run_file import RunFacts


@dataclass(frozen=True)
class PauseTarget:
    """The pause a call is handling: what both claim paths need."""

    key: QuestionKey
    #: The question text exactly as Squadron printed it.
    question: str
    #: The checkout the question is claimed in.
    checkout: Path
    member: Member
    #: The Context Forge id of ``checkout``, the id every ``cf -p`` call takes (261 D6).
    cf_project_id: str
    run_facts: RunFacts
    #: The agent's whole reply, when Squadron gave one. ``question`` is only its end.
    reply: str | None = None

    @property
    def asked(self) -> str:
        """What the answering run reads: the whole reply, so options stated before
        the last lines are there; ``question`` when Squadron gave no reply."""
        if self.reply is not None and self.reply.strip():
            return self.reply
        return self.question


def waiting_result(
    target: PauseTarget,
    reason: DeclineReason,
    detail: str | None,
    answering_run_id: str | None,
) -> HandlePauseResult:
    """A question left waiting on the PM, with why."""
    return HandlePauseResult(
        HandlePauseOutcome.WAITING_ON_PM,
        waiting_reason=reason,
        detail=detail,
        key=target.key,
        checkout=str(target.checkout),
        answering_run_id=answering_run_id,
    )


def superseded_result(
    target: PauseTarget, answering_run_id: str | None
) -> HandlePauseResult:
    """A claim that was no longer this caller's when it tried to settle it."""
    return HandlePauseResult(
        HandlePauseOutcome.SUPERSEDED,
        key=target.key,
        checkout=str(target.checkout),
        answering_run_id=answering_run_id,
    )


def finish(
    steps: Steps,
    deps: Deps,
    target: PauseTarget,
    answering_run_id: str,
    settled: SettleResult,
) -> HandlePauseResult:
    """A settle as a result: resume the run only when the question was answered, on
    the claim the settle took (262 D6)."""
    if isinstance(settled, Superseded):
        return superseded_result(target, answering_run_id)
    if isinstance(settled, Waiting):
        return waiting_result(target, settled.reason, settled.detail, answering_run_id)
    resumed = resume(steps, settled.claim, deps)
    return resumed_result(
        resumed, target.key, str(target.checkout), answering_run_id, settled.answer_seq
    )


def resume_answer(  # noqa: PLR0913 - the pieces of one resume
    steps: Steps,
    deps: Deps,
    key: QuestionKey,
    checkout: str,
    answer_seq: int,
    answering_run_id: str | None,
) -> HandlePauseResult:
    """Resume the question's run with a recorded answer that was not handed over, and
    report it as a result; a claim another attempt holds is ``resume_in_progress``."""
    resumed = claim_and_resume(steps, answer_seq, deps)
    if resumed is None:
        return skipped(SkipReason.RESUME_IN_PROGRESS, key, checkout)
    return resumed_result(resumed, key, checkout, answering_run_id, answer_seq)


def resumed_result(
    resumed: ResumeResult,
    key: QuestionKey,
    checkout: str,
    answering_run_id: str | None,
    answer_seq: int,
) -> HandlePauseResult:
    return HandlePauseResult(
        _OUTCOME_OF_RESUME[resumed.outcome],
        detail=resumed.detail,
        key=key,
        checkout=checkout,
        answering_run_id=answering_run_id,
        answer_seq=answer_seq,
    )


def claim_and_resume(steps: Steps, answer_seq: int, deps: Deps) -> ResumeResult | None:
    """Take the answer's resume claim, then resume on it. The stored final outcome
    when the answer already has one; ``None`` when another attempt holds the claim.

    Raises:
        SquadronError: See ``resume``.
    """
    claim = steps.run(RESUME_CLAIM, ResumeClaimRequest(answer_seq=answer_seq))
    if claim.claim is not None:
        return resume(steps, claim.claim, deps)
    if claim.final_outcome is None:
        return None
    return ResumeResult(claim.final_outcome, claim.final_detail, claim.final_log)


_OUTCOME_OF_RESUME = {
    ResumeOutcome.RESUMED: HandlePauseOutcome.RESUMED,
    ResumeOutcome.REFUSED: HandlePauseOutcome.REFUSED,
    ResumeOutcome.NOT_DELIVERED: HandlePauseOutcome.NOT_DELIVERED,
}


def skipped(
    reason: SkipReason,
    key: QuestionKey | None,
    checkout: str | None,
    detail: str | None = None,
) -> HandlePauseResult:
    """A call that left the pause alone."""
    return HandlePauseResult(
        HandlePauseOutcome.SKIPPED,
        skip_reason=reason,
        detail=detail,
        key=key,
        checkout=checkout,
    )
