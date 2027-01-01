"""The door under load: 16 clients against a real hub (slice 260, D18).

Five threads read ``decisions`` over 500 seeded answers, five write (``standing``,
``withdraw``, ``mark_read``), three ``send`` requests and three read ``inbox`` (slice
261: the caller's ``here`` travels with each). No call may be refused or unknown and
every one must finish within ``MAX_CALL_SECONDS``. While they call, a third machine is
invited and joins by code (slice 270): the exchange takes the write lock once, and no
call may be slowed past the bound by it. A second case makes 100 calls from
one thread against the idle hub and holds the median under ``MEDIAN_CALL_SECONDS``,
for ``decisions``, ``inbox`` and ``send`` each.
"""

from __future__ import annotations

import statistics
import threading
import time
from pathlib import Path

from hub_fixture import FIRST, two_machine_hub
from store.decision_support import LINT, NAMES, seed_programs

from load.door_load_support import (
    MAX_CALL_SECONDS,
    MEDIAN_CALL_SECONDS,
    SINGLE_THREAD_CALLS,
    START_SPREAD_SECONDS,
    THREADS,
    client_of,
    seed_answers,
    sixteen_bodies,
    timed,
    timed_with_here,
    worker,
)
from load.session_load import REPORTING, TICKING, hold_the_bounds

#: The machine that joins by code while the sixteen clients call, and how many of the
#: clients have started when it does.
THIRD_MACHINE = "gamma"
JOIN_AFTER_STARTED = 3


def test_sixteen_clients_none_refused_and_each_call_within_the_bound(
    tmp_path: Path,
) -> None:
    with two_machine_hub(tmp_path) as hub:
        hub.stop()
        seqs: list[int] = []
        hub.seed(lambda store: seqs.append(seed_answers(store)))
        hub.start()
        seconds: list[float] = []
        errors: list[BaseException] = []

        bodies = sixteen_bodies(hub, seqs)
        assert len(bodies) == THREADS
        threads = [
            threading.Thread(
                target=worker,
                args=(body, seconds, errors),
            )
            for body in bodies
        ]
        joined: list[str] = []

        def join_third_machine() -> None:
            try:
                hub.join(THIRD_MACHINE)
                joined.append(THIRD_MACHINE)
            except BaseException as error:  # noqa: BLE001 - reported by the assert
                errors.append(error)

        joiner = threading.Thread(target=join_third_machine)
        began = time.monotonic()
        for index, thread in enumerate(threads):
            thread.start()
            if index == JOIN_AFTER_STARTED:
                joiner.start()
            time.sleep(START_SPREAD_SECONDS)
        for thread in [*threads, joiner]:
            thread.join(120)

        assert not errors, errors
        assert all(not thread.is_alive() for thread in [*threads, joiner])
        assert joined == [THIRD_MACHINE]
        slowest = max(seconds)
        print(
            f"LOAD: {len(seconds)} calls in {time.monotonic() - began:.1f}s, "
            f"slowest {slowest:.3f}s, median {statistics.median(seconds):.3f}s"
        )
        assert slowest < MAX_CALL_SECONDS


def test_one_thread_on_the_idle_hub_has_a_median_under_the_bound(
    tmp_path: Path,
) -> None:
    with two_machine_hub(tmp_path) as hub:
        client, cert = client_of(hub, FIRST)

        seconds = [
            timed(client, cert, "decisions", {}, think_seconds=0)[0]
            for _ in range(SINGLE_THREAD_CALLS)
        ]

        median = statistics.median(seconds)
        print(f"LOAD: {SINGLE_THREAD_CALLS} calls, median {median * 1000:.1f} ms")
        assert median < MEDIAN_CALL_SECONDS


def test_inbox_and_send_on_the_idle_hub_have_a_median_under_the_bound(
    tmp_path: Path,
) -> None:
    with two_machine_hub(tmp_path) as hub:
        hub.stop()
        hub.seed(seed_programs)
        hub.start()
        client, cert = client_of(hub, FIRST)

        inbox = [
            timed_with_here(client, cert, "inbox", {}, think_seconds=0)[0]
            for _ in range(SINGLE_THREAD_CALLS)
        ]
        sends = [
            timed_with_here(
                client,
                cert,
                "send",
                {
                    "id": f"idle-{number}",
                    "to": NAMES[LINT],
                    "subject": "s",
                    "body": "b",
                },
                think_seconds=0,
            )[0]
            for number in range(SINGLE_THREAD_CALLS)
        ]

        for name, seconds in (("inbox", inbox), ("send", sends)):
            median = statistics.median(seconds)
            shown = f"median {median * 1000:.1f} ms"
            print(f"LOAD: {name} {SINGLE_THREAD_CALLS} calls, {shown}")
            assert median < MEDIAN_CALL_SECONDS


def test_fifty_ticking_sessions_beside_the_sixteen_clients(tmp_path: Path) -> None:
    """Slice 263, 8.6: 50 sessions on 10 members each tick every 2 s for 20 s while
    the sixteen clients run, and beside them the clients that record a user's words
    (slice 271), and ten page readers (slice 380) each signed in with its own code and
    reading, as often as a page does and over HTTPS, the one part it is on: two on each
    part (``page_readers`` lists them, slices 382 to 385). Both machines report runs
    documents at their size limit every ``REPORT_PERIOD_SECONDS`` (383) and have rules
    reports stored at theirs (385). The store holds 20,000 answers, and one machine
    reads the activity of a member with no rows through the door every second (384).
    Each session holds an open message of the user's, and one page writes another every
    second (386). Each session also opens and settles a case every five seconds, beside
    5,000 stored ones, which the activity's readers read (320). 200 of those wait on the
    user, some with one of the sessions behind them, and each session reads its inbox
    whole every five seconds, with ten notices in it (324). Ten carry on with an
    initiative and end a turn every five seconds, and ten mandates are held (325).
    Every tick is answered within ``MAX_TICK_SECONDS``, no session goes
    ``MAX_GAP_SECONDS`` between replies, every row stays live, and the sixteen clients
    and the recorders keep 260's bound."""
    hold_the_bounds(tmp_path, TICKING)


def test_fifty_reporting_sessions_beside_the_sixteen_clients(tmp_path: Path) -> None:
    """Slice 381: the same sessions, clients and page readers, each session ticking as
    often as a real one and also reporting what it is doing. The bounds are the same."""
    hold_the_bounds(tmp_path, REPORTING)
