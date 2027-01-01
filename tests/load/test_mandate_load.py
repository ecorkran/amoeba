"""The mandates by themselves (slice 325, 12.1): 200 that have not ended, each with its
steps behind it, and a machine whose report of its runs is at its size limit. Every
call that writes sweeps all of them, so a sweep is held to the bound of one call.
"""

from __future__ import annotations

import json
import statistics
import time
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Final

from hub_fixture import FIRST, FixtureHub, two_machine_hub
from user_configs import user_config

from amoeba.hub.store_open import open_hub_store
from amoeba.operations.runs_document import (
    LookupKind,
    OpenRun,
    RunLookup,
    RunsDocument,
    build_runs_document,
    runs_to_document,
)
from amoeba.operations.steps.models_mandates import (
    MANDATE_LOOK,
    MANDATE_NEXT,
    CarriedMandate,
    NextOutcome,
)
from amoeba.operations.sweep_times import sweep_times
from amoeba.store.case_sweep import cases_due, sweep_cases
from amoeba.store.machine_runs import put_machine_runs
from amoeba.store.mandate_values import MandateState
from amoeba.store.sql_machine_runs import RUNNING_STATUS
from amoeba.store.store import Store, Transaction
from load.door_load_support import (
    MAX_CALL_SECONDS,
    SESSION_MEMBERS,
    client_of,
    seed_answers,
    seed_session_members,
    session_member,
    timed,
)
from load.mandate_load import (
    STEPS_BEHIND,
    carried_terms,
    next_document,
    seed_mandate,
    seeded_run,
)

MANDATES: Final = 200
#: More runs than the machine's report has room for.
OTHER_RUNS: Final = 3_000
#: How many of the mandates have a turn ended through the door.
TURNS: Final = 20
TIMES: Final = sweep_times(user_config())
_SECOND: Final = timedelta(seconds=1)


def _conversation(number: int) -> str:
    return f"load-carried-{number}"


def _full_report(mandates: Sequence[int]) -> RunsDocument:
    """The machine's runs at the size limit, the run of every mandate's step going."""

    def going(run_id: str) -> OpenRun:
        return OpenRun(
            run_id=run_id,
            pipeline="p6",
            status=RUNNING_STATUS,
            working_directory="/work/" + "d" * 200,
            checkpoint=None,
            lookup=RunLookup(kind=LookupKind.NOT_A_PROJECT),
        )

    def full(runs: Sequence[OpenRun]) -> RunsDocument:
        return build_runs_document(
            paused=(), other_open=runs, completed=(), call_problems=()
        )

    others = [going(f"load-run-of-other-{number:06d}") for number in range(OTHER_RUNS)]
    fitting = len(full(others).open_runs) - len(mandates)
    # The mandates' own come last of what fits, so that a search reads all of it.
    own = [going(seeded_run(mandate)) for mandate in mandates]
    document = full([*others[:fitting], *own, *others[fitting:]])
    assert document.open_runs[fitting : fitting + len(own)] == tuple(own)
    assert document.left_out.open > 0, "the document is not at its limit"
    return document


def _seed(hub: FixtureHub) -> None:
    def seed(store: Store) -> None:
        seed_answers(store)
        seed_session_members(store)
        now = datetime.now(UTC)
        with store.write() as transaction:
            numbers = [
                seed_mandate(
                    transaction,
                    carried_terms(
                        number,
                        session_member(number),
                        1_000 * (number // SESSION_MEMBERS + 1),
                        _conversation(number),
                    ),
                    now,
                )
                for number in range(1, MANDATES + 1)
            ]
            put_machine_runs(
                transaction, json.dumps(runs_to_document(_full_report(numbers))), now
            )

    hub.seed(seed, FIRST)


def test_a_look_and_a_next_among_200_mandates_are_each_within_the_bound(
    tmp_path: Path,
) -> None:
    with two_machine_hub(tmp_path) as hub:
        hub.stop()
        _seed(hub)
        hub.start()
        client, cert = client_of(hub, FIRST)
        looks: list[float] = []
        nexts: list[float] = []

        for number in range(1, TURNS + 1):
            looking = {"conversation": _conversation(number)}
            took, looked = timed(client, cert, MANDATE_LOOK.name, looking, 0)
            looks.append(took)
            carried = CarriedMandate.model_validate(looked["carried"])
            document = next_document(carried)
            took, said = timed(client, cert, MANDATE_NEXT.name, document, 0)
            nexts.append(took)
            assert said["outcome"] == NextOutcome.STEP
            assert said["step"]["number"] == STEPS_BEHIND + 1  # type: ignore[index]

        for name, seconds in (("mandate_look", looks), ("mandate_next", nexts)):
            print(
                f"LOAD 325: {name} among {MANDATES}, slowest {max(seconds):.3f}s, "
                f"median {statistics.median(seconds) * 1000:.1f} ms"
            )
            assert max(seconds) < MAX_CALL_SECONDS


def test_each_sweep_of_200_mandates_is_within_the_bound(tmp_path: Path) -> None:
    """Every way one sweep can find all of them at once: their sessions gone with their
    runs going, the same once more with nothing to write, silent for too long, over by
    age, and past their keep time."""
    began_at = datetime.now(UTC)
    silent = began_at + timedelta(seconds=2 * TIMES.silent_seconds)
    aged = silent + timedelta(days=TIMES.open_days + 30)
    forgotten = aged + timedelta(days=TIMES.keep_days) + _SECOND
    moments = {
        "sessions gone": (began_at, MandateState.STANDING),
        "nothing due": (began_at, MandateState.STANDING),
        "silent": (silent, MandateState.HELD),
        "aged": (aged, MandateState.ENDED),
        "forgotten": (forgotten, None),
    }
    with two_machine_hub(tmp_path) as hub:
        hub.stop()
        _seed(hub)
        timings: dict[str, float] = {}

        def sweep_at_each(store: Store) -> None:
            for name, (now, state) in moments.items():
                with store.read() as transaction:
                    timings[f"{name}, asked"] = _seconds(cases_due, transaction, now)
                with store.write() as transaction:
                    timings[name] = _seconds(sweep_cases, transaction, now)
                assert _states(store) == ({} if state is None else {state: MANDATES})

        hub.seed(sweep_at_each, FIRST)

        shown = ", ".join(f"{name} {took:.3f}s" for name, took in timings.items())
        print(f"LOAD 325: sweeps of {MANDATES}: {shown}")
        assert max(timings.values()) < MAX_CALL_SECONDS
        with open_hub_store(hub.layout) as store, store.read() as transaction:
            left = transaction.execute("SELECT COUNT(*) FROM mandate_steps").fetchone()
        assert left == (0,)


def _seconds(
    swept: Callable[..., object], transaction: Transaction, now: datetime
) -> float:
    began = time.monotonic()
    swept(transaction, now, TIMES)
    return time.monotonic() - began


def _states(store: Store) -> dict[MandateState, int]:
    with store.read() as transaction:
        rows = transaction.execute(
            "SELECT state, COUNT(*) FROM mandates GROUP BY state"
        ).fetchall()
    return {MandateState(str(state)): int(str(count)) for state, count in rows}
