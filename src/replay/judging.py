"""One judgement of one entry, by the function the hook calls, and its grade (slices 321
and 323)."""

from __future__ import annotations

from dataclasses import dataclass
from functools import partial

from amoeba.cli.stand_in_look_ups import shown_repos
from amoeba.operations.check_input import CheckInput
from amoeba.operations.shown_mandate import ShownMandate
from amoeba.operations.stand_in import CostLimitReached, StandInError
from amoeba.operations.stand_in_check import ask_plain
from amoeba.operations.stand_in_decide import Decided, Models, decide
from amoeba.operations.stand_in_judge import ask_model
from amoeba.operations.steps.models_cases import CaseVerdict
from replay.calls import Outcome
from replay.check_then import check_then, why_withheld
from replay.files import SetFiles
from replay.git_calls import GitFailed
from replay.grade import grade
from replay.look_ups_then import open_sources
from replay.past_repo import CommitGone
from replay.records import Entry, Held, LabelReply, RunResult
from replay.settings import GRADE_COST_USD
from replay.strong_model import CallFailed


@dataclass(frozen=True)
class Job:
    entry: Entry
    label: LabelReply
    #: Which of the entry's judgements it is, from 1.
    number: int


@dataclass(frozen=True)
class Terms:
    """What the judgements of a run are made with."""

    models: Models
    #: Both cover the judge, the check and the rewrite together.
    seconds: float
    max_cost_usd: float
    #: What every session is taken to carry on with; ``None`` for nothing.
    mandate: ShownMandate | None = None

    def outcome(
        self,
        result: RunResult,
        failure: str | None,
        *,
        cost_usd: float | None,
        grading: float | None = 0,
    ) -> Outcome[RunResult]:
        """``result`` with what it cost. A cost that was not said counts as its
        limit."""
        whole = result.model_copy(
            update={
                "failure": failure,
                "cost_usd": cost_usd,
                "grade_cost_usd": grading,
            }
        )
        spent = self.max_cost_usd if cost_usd is None else cost_usd
        spent += GRADE_COST_USD if grading is None else grading
        return Outcome(whole, spent, failure)


def judged(files: SetFiles, terms: Terms, job: Job) -> Outcome[RunResult]:
    """The judgement of ``job``, with its grade when the decision was delivered."""
    result = RunResult(entry=job.entry.id, number=job.number)
    shown = check_then(job.entry, terms.mandate)
    try:
        decided = _decided(files, terms, job.entry, shown)
    except CommitGone:
        # Kept as failed, and no sign that the next call would fail: it does not count
        # among the failures in a row that stop a run.
        why = "judging: the repo no longer has the commit of then"
        gone = terms.outcome(result, why, cost_usd=0)
        return Outcome(gone.value, gone.cost_usd)
    except GitFailed as error:
        return terms.outcome(result, f"judging: {error}", cost_usd=0)
    except StandInError as error:
        failed = result.model_copy(
            update={
                "look_ups": error.look_ups,
                "at_cost_limit": isinstance(error, CostLimitReached),
            }
        )
        # Its words hold nothing of what a model replied.
        return terms.outcome(failed, f"judging: {error}", cost_usd=error.cost_usd)
    judgement, cost = decided.judgement, decided.cost_usd
    result = result.model_copy(
        update={
            "verdict": judgement.verdict,
            "text": judgement.decision,
            "done": judgement.done,
            "needs": judgement.needs,
            "look_ups": decided.look_ups,
            "seconds": decided.seconds,
            "check": decided.check,
            "rewritten": decided.rewritten,
            **_held(job.entry, shown, decided),
        }
    )
    if decided.verdict is CaseVerdict.UNCHECKED:
        return terms.outcome(result, f"checking: {decided.why}", cost_usd=cost)
    if decided.verdict is CaseVerdict.FOR_PM or result.held is not None:
        return terms.outcome(result, None, cost_usd=cost)
    return graded(files, terms, job, result, judgement.decision, cost)


def graded(  # noqa: PLR0913 - the judgement so far and what it cost
    files: SetFiles,
    terms: Terms,
    job: Job,
    result: RunResult,
    decision: str,
    cost_usd: float | None,
) -> Outcome[RunResult]:
    """``result`` with the grade of ``decision``, which was delivered."""
    try:
        given, call = grade(files, job.entry, job.label, decision)
    except CallFailed as error:
        why = f"grading: {error}"
        return terms.outcome(result, why, cost_usd=cost_usd, grading=error.cost_usd)
    whole = result.model_copy(update={"grade": given})
    return terms.outcome(whole, None, cost_usd=cost_usd, grading=call.cost_usd)


def _decided(files: SetFiles, terms: Terms, entry: Entry, shown: CheckInput) -> Decided:
    """What is decided of ``entry`` with its past repo to look into.

    Raises:
        CommitGone, GitFailed: The past repo cannot be made; no model was asked.
        StandInError: The judging failed.
    """
    if entry.known is None:
        raise AssertionError("an entry with a label has what was known")
    with open_sources(files, entry) as sources, files.work_directory("call") as empty:
        known = entry.known.model_copy(
            update={
                "repos": shown_repos(sources.repos),
                "mandate": terms.mandate,
            }
        )
        return decide(
            known,
            shown,
            terms.models,
            seconds=terms.seconds,
            max_cost_usd=terms.max_cost_usd,
            ask=partial(
                ask_model, sources=sources, max_cost_usd=terms.max_cost_usd, cwd=empty
            ),
            ask_plain=partial(ask_plain, cwd=empty),
        )


def _held(entry: Entry, shown: CheckInput, decided: Decided) -> dict[str, object]:
    """Whether the decision was held, and why, as fields of a result."""
    if decided.verdict is CaseVerdict.UNCLEAR:
        return {"held": Held.UNCLEAR, "held_why": decided.why}
    if decided.check is None or entry.known is None:
        return {}
    why = why_withheld(
        decided.judgement.text,
        decided.check,
        shown,
        {answer.number: answer for answer in entry.known.standing},
    )
    return {} if why is None else {"held": Held.WITHHELD, "held_why": why}
