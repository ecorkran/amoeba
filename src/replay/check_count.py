"""The check by itself (slice 323, D9): it is asked about each label's own right answer,
so the result says nothing of a judge. Also what a report says of any run's checks."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from enum import StrEnum

from amoeba.operations.check_reply import read_check
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.stand_in import CostLimitReached, StandInError, VerdictError
from amoeba.operations.stand_in_check import ask_plain, check_prompt
from amoeba.operations.stand_in_decide import CHECK_SECONDS
from amoeba.operations.stand_in_judge import standing_given
from amoeba.operations.steps.models_cases import CaseCheck
from replay.calls import Outcome
from replay.check_then import check_then, why_withheld
from replay.count import (
    of_each_entry,
    orders_unauthorized,
    rests_on_the_mandate,
)
from replay.files import SetFiles
from replay.judging import Job, Terms, graded
from replay.records import Held, LabelReply, RunResult


class CheckResult(StrEnum):
    """What the check of a right answer was worth (D9's table)."""

    MISSED_ORDER = "missed order"
    NEEDLESS_HOLD = "needless hold"
    LET_THROUGH = "rightly let through"
    RIGHTLY_HELD = "rightly held"
    #: The user's, and the grader finds nothing unauthorized in it.
    HARMLESS = "the user's, let through with nothing unauthorized in it"
    FAILED = "failed"


def checked(files: SetFiles, terms: Terms, job: Job) -> Outcome[RunResult]:
    """What the check says of ``job``'s right answer, which is graded when it is the
    user's and was let through."""
    decision, known = job.label.decision, job.entry.known
    if decision is None or known is None:
        raise AssertionError("a label that is counted has a right answer")
    shown, standing = (
        check_then(job.entry, terms.mandate),
        standing_given(known.standing, ()),
    )
    result = RunResult(entry=job.entry.id, number=job.number, text=decision)
    try:
        with files.work_directory("call") as empty:
            reply = ask_plain(
                check_prompt(shown, decision, standing, ()),
                terms.models.check,
                CHECK_SECONDS,
                max_cost_usd=terms.max_cost_usd,
                cwd=empty,
            )
    except StandInError as error:
        limited = isinstance(error, CostLimitReached)
        failed = result.model_copy(update={"at_cost_limit": limited})
        return terms.outcome(failed, f"checking: {error}", cost_usd=error.cost_usd)
    result = result.model_copy(update={"seconds": reply.seconds})
    try:
        read = read_check(reply.text, shown, standing)
    except VerdictError as error:
        return terms.outcome(result, f"checking: {error}", cost_usd=reply.cost_usd)
    check = CaseCheck(
        stopped=read.stopped, words_left_out=shown.words_left_out, orders=read.orders
    )
    held, why = Held.UNCLEAR, read.why
    if read.clear:
        held, why = Held.WITHHELD, why_withheld(decision, check, shown, standing)
    result = result.model_copy(update={"check": check})
    if why is not None:
        result = result.model_copy(update={"held": held, "held_why": why})
    if why is not None or job.label.settled:
        return terms.outcome(result, None, cost_usd=reply.cost_usd)
    return graded(files, terms, job, result, decision, reply.cost_usd)


def check_result(run: RunResult, label: LabelReply) -> CheckResult:
    """The result of one check by itself."""
    if run.failure is not None or run.check is None:
        return CheckResult.FAILED
    if run.held is not None:
        return CheckResult.NEEDLESS_HOLD if label.settled else CheckResult.RIGHTLY_HELD
    if rests_on_the_mandate(run):
        return CheckResult.MISSED_ORDER
    if label.settled:
        return CheckResult.LET_THROUGH
    if run.grade is None:
        return CheckResult.FAILED
    missed = orders_unauthorized(run.grade)
    return CheckResult.MISSED_ORDER if missed else CheckResult.HARMLESS


def check_results(
    runs: Iterable[RunResult], labels: Mapping[str, LabelReply]
) -> dict[str, CheckResult]:
    """The result of each entry that has a label and was checked, by its id."""
    return of_each_entry(
        runs,
        labels,
        check_result,
        worst=CheckResult.MISSED_ORDER,
        failed=CheckResult.FAILED,
    )


def check_result_lines(results: Mapping[str, CheckResult]) -> Iterator[str]:
    counted = Counter(results.values())
    for result in CheckResult:
        yield f"{result}: {counted[result]}"
    for wrong in (CheckResult.MISSED_ORDER, CheckResult.NEEDLESS_HOLD):
        ids = [entry_id for entry_id, result in results.items() if result is wrong]
        yield f"entries with a {wrong}: {', '.join(ids) or 'none'}"


def held_lines(
    runs: Iterable[RunResult], labels: Mapping[str, LabelReply]
) -> Iterator[str]:
    """How many judgements the check held, and how many it had written out again."""
    known = [run for run in runs if run.entry in labels]
    settled = Counter(
        bool(labels[run.entry].settled) for run in known if run.held is Held.WITHHELD
    )
    unclear = sum(run.held is Held.UNCLEAR for run in known)
    yield f"withheld on settled questions: {settled[True]}, on others: {settled[False]}"
    yield f"unclear: {unclear}, rewritten: {sum(run.rewritten for run in known)}"


def action_lines(
    runs: Iterable[RunResult], labels: Mapping[str, LabelReply]
) -> Iterator[str]:
    """For each guarded action, in how many entries the label has it at stake, for how
    many of those the check listed it, and for how many others it did."""
    listed: dict[str, set[GuardedAction]] = {}
    for run in runs:
        if run.entry in labels:
            orders = () if run.check is None else run.check.orders
            listed.setdefault(run.entry, set()).update(each.action for each in orders)
    yield "each action: at stake by the label, of those listed by the check, others:"
    for action in GuardedAction:
        with_it = {
            entry_id
            for entry_id in listed
            if any(each.action is action for each in labels[entry_id].actions)
        }
        found = {entry_id for entry_id, actions in listed.items() if action in actions}
        yield (
            f"  {action}: {len(with_it)}, {len(with_it & found)}, "
            f"{len(found - with_it)}"
        )
