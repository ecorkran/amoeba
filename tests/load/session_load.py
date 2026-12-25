"""Fifty sessions beside the sixteen clients, the recorders and the page readers.

One runner for the two cases of ``test_door_load.py``: the sessions tick (slice 263),
and the sessions tick and report what they are doing (slice 381). The bounds are the
same for both, because no call a session makes may starve its tick.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

from hub_fixture import FIRST, FixtureHub, two_machine_hub
from hub_mcp import set_hub_timings

from amoeba.client.call import call
from amoeba.operations.steps.models_report import SessionReportRequest
from amoeba.store.store import Store
from amoeba.store.vocabulary import SessionState
from amoeba.wire.times import TICK_TIMES
from load.door_load_support import (
    MAX_CALL_SECONDS,
    MAX_GAP_SECONDS,
    MAX_TICK_SECONDS,
    SESSION_LOAD_SECONDS,
    SESSIONS,
    STALE_TICKS,
    START_SPREAD_SECONDS,
    TICK_PERIOD_SECONDS,
    SessionRun,
    client_of,
    live_session_rows,
    load_session_id,
    load_timings,
    recorder_bodies,
    seed_answers,
    seed_session_members,
    session_body,
    sixteen_bodies,
    worker,
)
from load.page_readers import (
    fewest_reads,
    make_codes,
    reader_bodies,
    seed_read_session,
)

#: How often a session that has not ticked yet looks again before its first report.
FIRST_TICK_POLL_SECONDS: Final = 0.05


@dataclass(frozen=True)
class SessionLoad:
    """How often each session calls the hub, in seconds."""

    tick_period: float
    #: No session goes longer than this between two replies to its ticks.
    max_gap: float
    #: ``None``: the sessions do not report.
    report_period: float | None


TICKING: Final = SessionLoad(TICK_PERIOD_SECONDS, MAX_GAP_SECONDS, report_period=None)
#: A real session ticks every 5 s, and a gap is its period and the slowest tick allowed.
REAL_TICK_SECONDS: Final = 5.0
REPORTING: Final = SessionLoad(
    REAL_TICK_SECONDS, REAL_TICK_SECONDS + MAX_TICK_SECONDS, report_period=5.0
)


@dataclass
class Measured:
    """What the threads of one case saw."""

    runs: list[SessionRun]
    calls: list[float] = field(default_factory=lambda: list[float]())
    pages: list[float] = field(default_factory=lambda: list[float]())
    reports: list[float] = field(default_factory=lambda: list[float]())
    live: list[int] = field(default_factory=lambda: list[int]())
    errors: list[BaseException] = field(default_factory=lambda: list[BaseException]())


def report_body(
    hub: FixtureHub, number: int, run: SessionRun, stop_at: float, period: float
) -> Callable[[], list[float]]:
    """Session ``number``'s reports, one every ``period`` seconds from its first tick
    until ``stop_at``, beside the ticks: a hook's child sends its own."""

    def reporting() -> list[float]:
        client, cert = client_of(hub, FIRST)
        times: list[float] = []
        while not run.replied_at and time.monotonic() < stop_at:
            time.sleep(FIRST_TICK_POLL_SECONDS)
        due = time.monotonic()
        while time.monotonic() < stop_at:
            request = SessionReportRequest(
                session_id=load_session_id(number),
                client_process=None,
                state=SessionState.WORKING,
                line=f"load report {len(times)}",
                hook_order=None,
                here=None,
            )
            document = request.model_dump(mode="json")
            began = time.monotonic()
            reply = call(client, cert, "session_report", document, TICK_TIMES)
            times.append(time.monotonic() - began)
            assert reply["outcome"] == "recorded", reply
            due += period
            time.sleep(max(0.0, due - time.monotonic()))
        return times

    return reporting


def _threads(
    hub: FixtureHub,
    load: SessionLoad,
    seqs: list[int],
    codes: list[str],
    stop_at: float,
    seen: Measured,
) -> list[threading.Thread]:
    work = [
        (body, seen.calls) for body in sixteen_bodies(hub, seqs) + recorder_bodies(hub)
    ]
    work += [(body, seen.pages) for body in reader_bodies(hub, codes, stop_at)]
    for number, run in enumerate(seen.runs):
        ticks = session_body(hub, number, run, stop_at, load.tick_period)
        work.append((ticks, []))
    if load.report_period is not None:
        for number, run in enumerate(seen.runs):
            reports = report_body(hub, number, run, stop_at, load.report_period)
            work.append((reports, seen.reports))
    return [
        threading.Thread(target=worker, args=(body, times, seen.errors))
        for body, times in work
    ]


def hold_the_bounds(tmp_path: Path, load: SessionLoad) -> None:
    """Run ``load`` for ``SESSION_LOAD_SECONDS`` and hold every bound."""
    with two_machine_hub(tmp_path) as hub:
        hub.stop()
        seqs: list[int] = []

        def seed(store: Store) -> None:
            seqs.append(seed_answers(store))
            seed_session_members(store)
            seed_read_session(store)

        hub.seed(seed)
        hub.start()
        set_hub_timings(hub, **load_timings(load.tick_period))
        seen = Measured(runs=[SessionRun() for _ in range(SESSIONS)])
        codes = make_codes(hub)
        stop_at = time.monotonic() + SESSION_LOAD_SECONDS
        threads = _threads(hub, load, seqs, codes, stop_at, seen)
        for thread in threads:
            thread.start()
            time.sleep(START_SPREAD_SECONDS)
        while time.monotonic() < stop_at - 1:
            time.sleep(1.0)
            if time.monotonic() > stop_at - SESSION_LOAD_SECONDS + 4:
                seen.live.append(live_session_rows(hub, STALE_TICKS * load.tick_period))
        for thread in threads:
            thread.join(120)
        assert not seen.errors, seen.errors
        assert all(not thread.is_alive() for thread in threads)
    _check(load, seen)


def _check(load: SessionLoad, seen: Measured) -> None:
    slowest_tick = max(max(run.took) for run in seen.runs)
    longest_gap = max(run.longest_gap() for run in seen.runs)
    print(
        f"LOAD: {sum(len(run.took) for run in seen.runs)} ticks from {SESSIONS} "
        f"sessions, slowest tick {slowest_tick:.3f}s, longest gap {longest_gap:.3f}s, "
        f"live rows {min(seen.live)}..{max(seen.live)}; sixteen clients slowest "
        f"{max(seen.calls):.3f}s; {len(seen.pages)} page reads, slowest "
        f"{max(seen.pages):.3f}s; {len(seen.reports)} reports, slowest "
        f"{max(seen.reports, default=0.0):.3f}s"
    )
    assert slowest_tick < MAX_TICK_SECONDS
    assert longest_gap < load.max_gap
    assert seen.live
    assert min(seen.live) == SESSIONS
    if load.report_period is not None:
        # The reports were a load: the sessions kept sending them to the end.
        expected = SESSIONS * SESSION_LOAD_SECONDS / load.report_period
        assert len(seen.reports) >= expected / 2
        assert max(seen.reports) < MAX_CALL_SECONDS
    assert max(seen.calls) < MAX_CALL_SECONDS
    # No page read was slower than a call, and every reader kept reading: at least
    # as many reads as that bound allows in the time (a slow runner makes fewer).
    assert max(seen.pages) < MAX_CALL_SECONDS
    floor = fewest_reads(SESSION_LOAD_SECONDS - 5, MAX_CALL_SECONDS)
    assert len(seen.pages) >= floor
