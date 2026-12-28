"""Several calls at a time within a cost cap (slice 321, D7), with functions in place of
the calls."""

from __future__ import annotations

import os
import signal
import threading
import time
from collections.abc import Callable

import pytest

from replay.calls import CallsMade, Outcome, Stop, run_calls
from replay.settings import CALLS_AT_A_TIME, FAILURES_IN_A_ROW

type Do = Callable[[int], Outcome[str]]


def _run(
    jobs: int, do: Do, *, limit: float = 1.0, cap: float = 1000.0
) -> tuple[CallsMade, dict[int, str]]:
    kept: dict[int, str] = {}

    def keep(job: int, value: str) -> None:
        assert job not in kept
        kept[job] = value

    made = run_calls(list(range(jobs)), do, limit_usd=limit, cap_usd=cap, keep=keep)
    return made, kept


def _right(cost: float | None = 0.1) -> Outcome[str]:
    return Outcome("right", cost)


def _wrong(cost: float | None = 0.0) -> Outcome[str]:
    return Outcome("wrong", cost, "it failed")


def _in_turn(*fails: bool) -> Do:
    """Jobs that end in their order, each failing or not as ``fails`` says."""
    turns = [threading.Event() for _ in range(len(fails) + 1)]
    turns[0].set()

    def do(job: int) -> Outcome[str]:
        turns[job].wait(20)
        time.sleep(0.02)  # so that the one before is taken first
        turns[job + 1].set()
        return _wrong() if fails[job] else _right()

    return do


def test_every_job_is_done_and_never_more_than_six_at_a_time() -> None:
    lock = threading.Lock()
    now: set[int] = set()
    most = 0

    def do(job: int) -> Outcome[str]:
        nonlocal most
        with lock:
            now.add(job)
            most = max(most, len(now))
        time.sleep(0.01)
        with lock:
            now.remove(job)
        return _right()

    made, kept = _run(40, do)

    assert most == CALLS_AT_A_TIME == 6
    assert sorted(kept) == list(range(40))
    assert made.stop is None and made.spent_usd == pytest.approx(4.0)


@pytest.mark.parametrize("cost", [1.0, 0.7, None])
def test_the_cap_is_never_passed(cost: float | None) -> None:
    lock = threading.Lock()
    spent, under_way, most = 0.0, 0, 0.0

    def do(job: int) -> Outcome[str]:
        nonlocal spent, under_way, most
        with lock:
            under_way += 1
            most = max(most, spent + under_way)
        time.sleep(0.002 * (job % 4))
        with lock:
            under_way -= 1
            spent += 1.0 if cost is None else cost
        return _right(cost)

    made, kept = _run(100, do, cap=10.0)

    assert most <= 10.0
    assert made.stop is Stop.COST
    assert made.spent_usd == pytest.approx(spent)
    assert 9.0 < spent <= 10.0
    assert sorted(kept) == list(range(len(kept)))


def test_a_cap_under_one_limit_starts_nothing() -> None:
    made, kept = _run(3, lambda _: _right(), limit=2.0, cap=1.9)

    assert (made.stop, made.spent_usd, kept) == (Stop.COST, 0.0, {})


def test_no_jobs_are_done_at_once() -> None:
    assert _run(0, lambda _: _right())[0] == CallsMade(0.0, None, None)


def test_four_failures_and_a_success_go_on() -> None:
    fails = [*[True] * 4, False, *[True] * 4, False]

    made, kept = _run(len(fails), _in_turn(*fails))

    assert made.stop is None
    assert [kept[job] == "wrong" for job in range(len(fails))] == fails


def test_five_failures_in_a_row_stop_and_are_not_kept() -> None:
    fails = [True, False, *[True] * 30]

    made, kept = _run(len(fails), _in_turn(*fails))

    assert made.stop is Stop.FAILURES and made.last_failure == "it failed"
    assert kept == {0: "wrong", 1: "right"}


def test_a_success_under_way_when_the_calls_stop_is_kept() -> None:
    fails = [*[True] * FAILURES_IN_A_ROW, False, *[True] * 20]

    made, kept = _run(len(fails), _in_turn(*fails))

    assert made.stop is Stop.FAILURES
    assert kept == {FAILURES_IN_A_ROW: "right"}


def test_failures_at_the_end_are_kept_when_nothing_stopped_the_calls() -> None:
    made, kept = _run(4, _in_turn(False, True, True, True))

    assert made.stop is None
    assert [kept[job] for job in range(4)] == ["right", "wrong", "wrong", "wrong"]


def test_an_interrupt_starts_no_new_call_and_keeps_what_there_is() -> None:
    began: list[int] = []

    def do(job: int) -> Outcome[str]:
        began.append(job)
        if job == 0:
            time.sleep(0.05)
            os.kill(os.getpid(), signal.SIGINT)
        time.sleep(0.2)
        return _wrong() if job == 1 else _right()

    made, kept = _run(20, do)

    assert made.stop is Stop.INTERRUPT
    assert sorted(began) == list(range(CALLS_AT_A_TIME))
    assert sorted(kept) == [0, 2, 3, 4, 5]
    assert signal.getsignal(signal.SIGINT) is signal.default_int_handler
