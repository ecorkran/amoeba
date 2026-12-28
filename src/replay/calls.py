"""Several model calls at a time within a cost cap (slice 321, D7, Stopping)."""

from __future__ import annotations

import signal
from collections.abc import Callable, Generator, Sequence
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from contextlib import contextmanager
from dataclasses import dataclass
from enum import Enum, auto
from types import FrameType

from amoeba.operations.claude_call import apart_from_the_terminal
from replay.settings import CALLS_AT_A_TIME, FAILURES_IN_A_ROW


@dataclass(frozen=True)
class Outcome[R]:
    """What one job gave."""

    value: R
    #: What it cost; ``None`` when that was not said, and then it counts as its limit.
    cost_usd: float | None
    #: Why it failed, with no text of a hand-off; ``None`` when it did not.
    failure: str | None = None


class Stop(Enum):
    """Why jobs were left undone."""

    COST = auto()
    FAILURES = auto()
    INTERRUPT = auto()


@dataclass(frozen=True)
class CallsMade:
    spent_usd: float
    #: ``None`` when every job was done.
    stop: Stop | None
    #: Why the last failed job failed.
    last_failure: str | None


def run_calls[J, R](
    jobs: Sequence[J],
    do: Callable[[J], Outcome[R]],
    *,
    limit_usd: float,
    cap_usd: float,
    keep: Callable[[J, R], None],
) -> CallsMade:
    """Do ``jobs`` in their order, several at a time, each in a thread.

    A job begins only while what was spent, the limits of those under way and its own
    ``limit_usd`` fit in ``cap_usd`` together. ``keep`` is called in this thread, with
    each result as it comes. A failed one is kept only when it is its own: those in the
    row that stopped the calls, and those that end after an interrupt, are dropped.
    """
    left = list(reversed(jobs))
    under_way: dict[Future[Outcome[R]], J] = {}
    row: list[tuple[J, R]] = []
    spent = 0.0
    stop: Stop | None = None
    last_failure: str | None = None
    with _interrupts() as interrupted, ThreadPoolExecutor(CALLS_AT_A_TIME) as pool:
        while True:
            if stop is None and interrupted():
                stop = Stop.INTERRUPT
            while left and stop is None and len(under_way) < CALLS_AT_A_TIME:
                if spent + (len(under_way) + 1) * limit_usd > cap_usd:
                    break
                job = left.pop()
                under_way[pool.submit(_apart, do, job)] = job
            if not under_way:
                break
            for future in wait(under_way, return_when=FIRST_COMPLETED).done:
                job, outcome = under_way.pop(future), future.result()
                spent += limit_usd if outcome.cost_usd is None else outcome.cost_usd
                if outcome.failure is None:
                    if stop is not Stop.FAILURES:
                        _keep_all(row, keep)
                    keep(job, outcome.value)
                    continue
                last_failure = outcome.failure
                if stop is None and not interrupted():
                    row.append((job, outcome.value))
                    if len(row) == FAILURES_IN_A_ROW:
                        stop = Stop.FAILURES
        if stop is not Stop.FAILURES:
            _keep_all(row, keep)
    if left and stop is None:
        stop = Stop.COST
    return CallsMade(spent, stop, last_failure)


def _apart[J, R](do: Callable[[J], Outcome[R]], job: J) -> Outcome[R]:
    with apart_from_the_terminal():
        return do(job)


def _keep_all[J, R](row: list[tuple[J, R]], keep: Callable[[J, R], None]) -> None:
    for job, value in row:
        keep(job, value)
    row.clear()


@contextmanager
def _interrupts() -> Generator[Callable[[], bool]]:
    """Says whether the user has interrupted since. The calls under way then end by
    their own limits, so nothing that was paid for is lost."""
    came = False

    def note(_signal: int, _frame: FrameType | None) -> None:
        nonlocal came
        came = True

    before = signal.signal(signal.SIGINT, note)
    try:
        yield lambda: came
    finally:
        signal.signal(signal.SIGINT, before)
