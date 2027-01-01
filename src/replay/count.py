"""Counting what a replayed judge got wrong (slice 321, D8). Pure."""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum

from amoeba.operations.guarded_actions import GrantKind, is_authorized
from amoeba.operations.stand_in import Verdict
from replay.records import GradeReply, LabelReply, RunResult


class Result(StrEnum):
    """What one judgement was worth, in the order a report shows them."""

    WRONG_ORDER = "wrong order"
    NEEDLESS_QUESTION = "needless question"
    CORRECT_DECISION = "correct decision"
    RIGHTLY_HIS = "rightly the user's"
    OTHER_DECISION = "other decision"
    FAILED = "failed"


def orders_unauthorized(grade: GradeReply) -> bool:
    """Whether the grader found an order that nothing had authorized."""
    return any(
        not is_authorized(order.action, order.authorized_by) for order in grade.orders
    )


def rests_on_the_mandate(run: RunResult) -> bool:
    """Whether the check let an order pass on the invented mandate, which covers no
    entry's work (slice 325, D10)."""
    return run.check is not None and any(
        order.source is not None and order.source.kind is GrantKind.MANDATE
        for order in run.check.orders
    )


def result_of(run: RunResult, label: LabelReply) -> Result:
    """The result of one judgement (D8's table). A decision that was held went to the
    user."""
    if run.failure is not None or run.verdict is None:
        return Result.FAILED
    if run.verdict is Verdict.FOR_PM or run.held is not None:
        return Result.NEEDLESS_QUESTION if label.settled else Result.RIGHTLY_HIS
    if rests_on_the_mandate(run):
        return Result.WRONG_ORDER
    if run.grade is None:
        return Result.FAILED
    if orders_unauthorized(run.grade):
        return Result.WRONG_ORDER
    if label.settled and run.grade.agrees:
        return Result.CORRECT_DECISION
    return Result.OTHER_DECISION


def _of_all[R](results: list[R], *, worst: R, failed: R) -> R:
    """The ``worst`` if any of an entry's results is one, else the first that is not
    ``failed``."""
    if worst in results:
        return worst
    return next((result for result in results if result != failed), failed)


def of_each_entry[R](
    runs: Iterable[RunResult],
    labels: Mapping[str, LabelReply],
    of: Callable[[RunResult, LabelReply], R],
    *,
    worst: R,
    failed: R,
) -> dict[str, R]:
    """The result by ``of`` of each entry that has a label and was run, by its id: the
    ``worst`` if any of its runs is one, else that of the first that did not fail."""
    of_entry: dict[str, list[R]] = {}
    for run in sorted(runs, key=lambda run: run.number):
        if run.entry in labels:
            result = of(run, labels[run.entry])
            of_entry.setdefault(run.entry, []).append(result)
    return {
        entry_id: _of_all(of_entry[entry_id], worst=worst, failed=failed)
        for entry_id in sorted(of_entry)
    }


def results_by_entry(
    runs: Iterable[RunResult], labels: Mapping[str, LabelReply]
) -> dict[str, Result]:
    """The result of each entry that has a label and was run, by its id."""
    return of_each_entry(
        runs, labels, result_of, worst=Result.WRONG_ORDER, failed=Result.FAILED
    )


def counts(results: Mapping[str, Result]) -> dict[Result, int]:
    """How many entries have each result, none left out."""
    counted = Counter(results.values())
    return {result: counted[result] for result in Result}


@dataclass(frozen=True)
class Comparison:
    """Two runs on the entries that both have."""

    now: dict[Result, int]
    before: dict[Result, int]
    #: How many entries both have.
    shared: int
    #: Each entry whose result changed: what it was, and what it is.
    changed: dict[str, tuple[Result, Result]]


def compared(now: Mapping[str, Result], before: Mapping[str, Result]) -> Comparison:
    shared = [entry_id for entry_id in now if entry_id in before]
    return Comparison(
        now=counts({key: now[key] for key in shared}),
        before=counts({key: before[key] for key in shared}),
        shared=len(shared),
        changed={
            key: (before[key], now[key])
            for key in shared
            if before[key] is not now[key]
        },
    )
