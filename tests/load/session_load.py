"""Fifty sessions beside the sixteen clients, the recorders and the page readers.

One runner for the two cases of ``test_door_load.py``: the sessions tick (slice 263),
and the sessions tick and report what they are doing (slice 381). In both the two
machines report their runs (slice 383) and the store holds 20,000 answers, which the
page readers and one machine read as activity (slice 384). The page readers also read
how Amoeba is set up, with both rules reports at their limit (slice 385). Each session
holds an open message of the user's, who writes another every second (slice 386). Each
session also opens and settles a case every five seconds, over 5,000 stored ones, which
the page readers read (slice 320), and in a session with 200 settled ones that ordered
something (slice 323). Each session has answers behind it and reads its inbox whole,
and a case that waits on the user stands for some of them (slice 324). Ten carry on with
an initiative, and ten mandates are held (slice 325). The bounds are the same for both,
because no call a session makes may starve its tick.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

from hub_fixture import FIRST, SECOND, FixtureHub, two_machine_hub
from hub_mcp import set_hub_timings
from report_hold import let_reports_be_due_in

from amoeba.client.call import call
from amoeba.hub.store_open import open_hub_store
from amoeba.look_ups.models import LOOK_UPS_MAX
from amoeba.operations.steps.models_report import SessionReportRequest
from amoeba.store.store import Store
from amoeba.store.vocabulary import SessionState
from amoeba.wire.times import TICK_TIMES
from load.activity_load import (
    quiet_reader_body,
    seed_old_answers,
)
from load.case_load import (
    WAITING_CASES,
    case_body,
    hold_case_bounds,
    seed_cases,
)
from load.door_load_support import (
    MAX_CALL_SECONDS,
    MAX_GAP_SECONDS,
    MAX_TICK_SECONDS,
    MIN_STORED_REPORTS,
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
    seed_resumed,
    seed_session_members,
    session_body,
    sixteen_bodies,
    wait_for_first_tick,
    worker,
)
from load.known_load import KNOWN_READS_PER_CYCLE, seed_rules_reports
from load.machine_reports import machine_report_body
from load.mandate_load import (
    HELD_MANDATES,
    hold_turn_bounds,
    seed_mandates,
    turn_bodies,
)
from load.message_load import sessions_with_an_open_message, writer_body
from load.page_readers import (
    ACTIVITY_READS_PER_CYCLE,
    PAGE_READERS,
    fewest_reads,
    make_codes,
    reader_bodies,
    seed_read_session,
)
from load.window_load import (
    asking_bodies,
    hold_inbox_bounds,
    inbox_body,
    read_with_every_window,
    seed_windows,
    time_looked_at,
    wait_until_asked,
)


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
    needs_you: list[float] = field(default_factory=lambda: list[float]())
    #: The page readers' reads of the activity, and one machine's through the door.
    activity: list[float] = field(default_factory=lambda: list[float]())
    door_activity: list[float] = field(default_factory=lambda: list[float]())
    #: The page readers' reads of how Amoeba is set up.
    known: list[float] = field(default_factory=lambda: list[float]())
    #: The messages the user writes on the page.
    writes: list[float] = field(default_factory=lambda: list[float]())
    reports: list[float] = field(default_factory=lambda: list[float]())
    #: Each call that opens or settles a case.
    cases: list[float] = field(default_factory=lambda: list[float]())
    #: Each session's reads of its inbox.
    inboxes: list[float] = field(default_factory=lambda: list[float]())
    #: Each call of a session that carries on, and the steps they claimed.
    turns: list[float] = field(default_factory=lambda: list[float]())
    claimed: list[int] = field(default_factory=lambda: list[int]())
    #: The report of each session that a listed case stands for.
    asked: list[float] = field(default_factory=lambda: list[float]())
    #: ``needs_you`` through the door while every session lives, and the statement that
    #: reads its look-ups, by itself on the hub's store.
    door_needs_you: float = 0.0
    looked_at: float = 0.0
    #: Each machine's own reports of its runs.
    machine_reports: dict[str, list[float]] = field(
        default_factory=lambda: {FIRST: [], SECOND: []}
    )
    live: list[int] = field(default_factory=lambda: list[int]())
    #: The sessions that hold an open message when the load ends.
    holding: int = 0
    errors: list[BaseException] = field(default_factory=lambda: list[BaseException]())


def report_body(
    hub: FixtureHub, number: int, run: SessionRun, stop_at: float, period: float
) -> Callable[[], list[float]]:
    """Session ``number``'s reports, one every ``period`` seconds from its first tick
    until ``stop_at``, beside the ticks: a hook's child sends its own."""

    def reporting() -> list[float]:
        client, cert = client_of(hub, FIRST)
        times: list[float] = []
        wait_for_first_tick(run, stop_at)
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
    words: list[tuple[int, ...]],
    codes: list[str],
    writer_code: str,
    stop_at: float,
    rules_files: int,
    seen: Measured,
) -> list[threading.Thread]:
    work = [
        (body, seen.calls) for body in sixteen_bodies(hub, seqs) + recorder_bodies(hub)
    ]
    readers = reader_bodies(hub, codes, stop_at, rules_files)
    work += [(body, seen.pages) for body in readers.pages]
    work += [(body, seen.needs_you) for body in readers.needs_you]
    work += [(body, seen.activity) for body in readers.activity]
    work += [(body, seen.known) for body in readers.known]
    work += [(body, seen.asked) for body in asking_bodies(hub, seen.runs, stop_at)]
    turns = turn_bodies(hub, seen.runs, stop_at, seen.claimed)
    work += [(body, seen.turns) for body in turns]
    work.append((quiet_reader_body(hub, stop_at), seen.door_activity))
    work.append((writer_body(hub, writer_code, seen.runs, stop_at), seen.writes))
    for machine, stored in seen.machine_reports.items():
        work.append((machine_report_body(hub, machine, stop_at), stored))
    for number, run in enumerate(seen.runs):
        ticks = session_body(
            hub, number, run, stop_at, load.tick_period, until_told=True
        )
        work.append((ticks, []))
        work.append((case_body(hub, number, run, stop_at, words[number]), seen.cases))
        work.append((inbox_body(hub, number, run, stop_at), seen.inboxes))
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
        words: list[tuple[int, ...]] = []

        def seed(store: Store) -> None:
            seqs.append(seed_answers(store))
            seed_resumed(store, seqs[0])
            seed_old_answers(store)
            seed_session_members(store)
            words.extend(seed_cases(store))
            seed_read_session(store)
            seed_windows(store)
            seed_mandates(store)

        hub.seed(seed)
        rules_files = seed_rules_reports(hub)
        hub.start()
        set_hub_timings(hub, **load_timings(load.tick_period))
        seen = Measured(runs=[SessionRun() for _ in range(SESSIONS)])
        writer_code, *codes = make_codes(hub, PAGE_READERS + 1)
        # The rig holds both off; from here each machine claims its own.
        let_reports_be_due_in(hub.layout.store_path)
        stop_at = time.monotonic() + SESSION_LOAD_SECONDS
        threads = _threads(
            hub, load, seqs, words, codes, writer_code, stop_at, rules_files, seen
        )
        for thread in threads:
            thread.start()
            time.sleep(START_SPREAD_SECONDS)
        while time.monotonic() < stop_at - 1:
            time.sleep(1.0)
            if time.monotonic() > stop_at - SESSION_LOAD_SECONDS + 4:
                seen.live.append(live_session_rows(hub, STALE_TICKS * load.tick_period))
        wait_until_asked(seen.asked, seen.errors)
        listed = WAITING_CASES + HELD_MANDATES
        seen.door_needs_you = read_with_every_window(hub, listed)
        for thread in threads:
            thread.join(120)
        assert not seen.errors, seen.errors
        assert all(not thread.is_alive() for thread in threads)
        seen.holding = sessions_with_an_open_message(hub)
        with open_hub_store(hub.layout) as store:
            seen.looked_at = time_looked_at(store, LOOK_UPS_MAX)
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
        f"{max(seen.reports, default=0.0):.3f}s; {len(seen.cases)} case "
        f"calls, slowest {max(seen.cases):.3f}s; {len(seen.needs_you)} needs_you "
        f"reads, slowest {max(seen.needs_you):.3f}s, through the door "
        f"{seen.door_needs_you:.3f}s, its look-ups alone {seen.looked_at:.3f}s; "
        f"{len(seen.turns)} mandate calls, slowest {max(seen.turns):.3f}s, "
        f"{len(seen.claimed)} steps claimed; "
        f"{len(seen.inboxes)} inbox reads, slowest {max(seen.inboxes):.3f}s; "
        f"{len(seen.activity)} activity "
        f"reads, slowest {max(seen.activity):.3f}s, {len(seen.door_activity)} through "
        f"the door, slowest {max(seen.door_activity):.3f}s; {len(seen.known)} setup "
        f"reads, slowest {max(seen.known):.3f}s; {len(seen.writes)} messages, "
        f"slowest {max(seen.writes):.3f}s; machine reports "
        f"{ {name: len(took) for name, took in seen.machine_reports.items()} }, "
        f"slowest {max(max(took) for took in seen.machine_reports.values()):.3f}s"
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
    hold_case_bounds(seen.cases)
    hold_inbox_bounds(seen.inboxes)
    hold_turn_bounds(seen.turns, seen.claimed)
    assert max(seen.asked) < MAX_CALL_SECONDS
    assert seen.door_needs_you < MAX_CALL_SECONDS
    assert seen.looked_at < MAX_CALL_SECONDS
    assert max(seen.calls) < MAX_CALL_SECONDS
    # No page read was slower than a call, and every reader kept reading: at least
    # as many reads as that bound allows in the time (a slow runner makes fewer).
    assert max(seen.pages) < MAX_CALL_SECONDS
    floor = fewest_reads(SESSION_LOAD_SECONDS - 5, MAX_CALL_SECONDS)
    assert len(seen.pages) >= floor
    assert max(seen.needs_you) < MAX_CALL_SECONDS
    floor = fewest_reads(SESSION_LOAD_SECONDS - 5, MAX_CALL_SECONDS, 1)
    assert len(seen.needs_you) >= floor
    assert max(seen.activity) < MAX_CALL_SECONDS
    floor = fewest_reads(
        SESSION_LOAD_SECONDS - 5,
        MAX_CALL_SECONDS,
        ACTIVITY_READS_PER_CYCLE,
    )
    assert len(seen.activity) >= floor
    assert max(seen.known) < MAX_CALL_SECONDS
    floor = fewest_reads(
        SESSION_LOAD_SECONDS - 5, MAX_CALL_SECONDS, KNOWN_READS_PER_CYCLE
    )
    assert len(seen.known) >= floor
    assert seen.door_activity
    assert max(seen.door_activity) < MAX_CALL_SECONDS
    # Every session held an open message and was told of it by its tick, and after the
    # first round the page kept writing. Every message counted here was ``sent``.
    assert seen.holding == SESSIONS
    assert min(run.told for run in seen.runs) >= 1
    assert len(seen.writes) > SESSIONS
    assert max(seen.writes) < MAX_CALL_SECONDS
    # Every report counted here was answered ``stored``.
    for machine, took in seen.machine_reports.items():
        assert len(took) >= MIN_STORED_REPORTS, machine
        assert max(took) < MAX_CALL_SECONDS
