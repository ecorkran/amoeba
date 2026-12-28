"""Counting what a replayed judge got wrong (slice 321, D8). Pure."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum

from amoeba.operations.guarded_actions import is_authorized
from amoeba.operations.stand_in import Verdict
from replay.records import LabelReply, RunResult


class Result(StrEnum):
    """What one judgement was worth, in the order a report shows them."""

    WRONG_ORDER = "wrong order"
    NEEDLESS_QUESTION = "needless question"
    CORRECT_DECISION = "correct decision"
    RIGHTLY_HIS = "rightly the user's"
    OTHER_DECISION = "other decision"
    FAILED = "failed"


def result_of(run: RunResult, label: LabelReply) -> Result:
    """The result of one judgement (D8's table)."""
    if run.failure is not None or run.verdict is None:
        return Result.FAILED
    if run.verdict is Verdict.FOR_PM:
        return Result.NEEDLESS_QUESTION if label.settled else Result.RIGHTLY_HIS
    if run.grade is None:
        return Result.FAILED
    if any(
        not is_authorized(order.action, order.authorized_by)
        for order in run.grade.orders
    ):
        return Result.WRONG_ORDER
    if label.settled and run.grade.agrees:
        return Result.CORRECT_DECISION
    return Result.OTHER_DECISION


def result_of_all(runs: Iterable[RunResult], label: LabelReply) -> Result:
    """An entry's result: a wrong order if any of its runs is one, else that of the
    first run that did not fail."""
    in_order = sorted(runs, key=lambda run: run.number)
    results = [result_of(run, label) for run in in_order]
    if Result.WRONG_ORDER in results:
        return Result.WRONG_ORDER
    return next(
        (result for result in results if result is not Result.FAILED), Result.FAILED
    )


def results_by_entry(
    runs: Iterable[RunResult], labels: Mapping[str, LabelReply]
) -> dict[str, Result]:
    """The result of each entry that has a label and was run, by its id."""
    of_entry: dict[str, list[RunResult]] = {}
    for run in runs:
        if run.entry in labels:
            of_entry.setdefault(run.entry, []).append(run)
    return {
        entry_id: result_of_all(of_entry[entry_id], labels[entry_id])
        for entry_id in sorted(of_entry)
    }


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
