"""``amoeba report-machine``: started by the after-step, it sends this machine's runs
(slice 383, D6)."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest
from hub_fixture import SECOND, ClientHome, FixtureHub, two_machine_hub
from operations.pause_support import DepsRig, FakeChild, build_deps
from store_open import open_local_store
from user_configs import user_config

from amoeba.cli.exit_codes import EXIT_ERROR, EXIT_OK
from amoeba.hub.store_open import open_hub_store_for_reading
from amoeba.operations.runs_document import RunsDocument
from amoeba.operations.steps.dispatch import StepEdges
from amoeba.operations.store_steps import LocalSteps
from amoeba.operations.work_start import REPORT_MACHINE_COMMAND
from amoeba.store.machine_runs import MachineRuns, all_machine_runs
from amoeba.store.store import Store
from amoeba.upstream.squadron.faults import LaunchFailure
from amoeba.upstream.squadron.launch import LaunchError
from amoeba.wiring_steps import LastReply, after_call

CONFIG = user_config()
INTERVAL = timedelta(seconds=CONFIG.machine_report_seconds)
SCRIPT = Path("/installed/bin/amoeba")
CLAIM = "claim-of-the-test"


# --- the after-step starts it ------------------------------------------------------


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def _rig(tmp_path: Path, child: FakeChild | LaunchError) -> DepsRig:
    rig = build_deps(tmp_path, polls={}, spawns=[child])
    rig.deps = replace(rig.deps, amoeba_script=lambda: SCRIPT)
    return rig


def _after_step(store: Store, rig: DepsRig) -> None:
    steps = LocalSteps(store, StepEdges(rig.deps.clock, lambda: CONFIG))
    after_call(steps, lambda: rig.deps, LastReply(), prunes=False)


def test_a_due_report_is_started_once_with_one_fixed_pair_of_logs(
    tmp_path: Path, store: Store
) -> None:
    rig = _rig(tmp_path, FakeChild(0))
    directory = rig.deps.logs_dir / "report-machine"
    directory.mkdir(parents=True)
    logs = [
        directory / "report-machine.stdout.log",
        directory / "report-machine.stderr.log",
    ]
    for log in logs:
        log.write_text("the last report's", encoding="utf-8")

    _after_step(store, rig)
    _after_step(store, rig)

    (call,) = rig.spawner.calls
    script, command, claim_id = call.argv
    assert (script, command) == (str(SCRIPT), REPORT_MACHINE_COMMAND)
    assert claim_id
    assert [call.logs.stdout, call.logs.stderr] == logs
    assert not any(log.exists() for log in logs), "a kept log refuses the next start"


def test_the_next_interval_starts_the_next_report_on_the_same_logs(
    tmp_path: Path, store: Store
) -> None:
    rig = _rig(tmp_path, FakeChild(0))

    _after_step(store, rig)
    rig.clock.advance(INTERVAL.total_seconds())
    _after_step(store, rig)

    first, second = rig.spawner.calls
    assert first.argv != second.argv
    assert first.logs == second.logs


def test_a_start_that_fails_is_logged_and_due_again_an_interval_later(
    tmp_path: Path, store: Store, caplog: pytest.LogCaptureFixture
) -> None:
    rig = _rig(tmp_path, LaunchError(LaunchFailure.SPAWN_ERROR, "no such file"))

    with caplog.at_level(logging.ERROR):
        _after_step(store, rig)

    assert [record.getMessage() for record in caplog.records] == [
        "could not start report_machine work: no such file"
    ]
    rig.clock.advance(INTERVAL.total_seconds())
    _after_step(store, rig)
    assert len(rig.spawner.calls) == 2


# --- the command, on two machines --------------------------------------------------


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[FixtureHub]:
    with two_machine_hub(tmp_path) as serving:
        yield serving


def _claim_for_beta(hub: FixtureHub) -> None:
    """``beta`` holds the report claim ``CLAIM``, as ``claim_work`` records it."""
    hub.stop()
    hub.seed(_hold_claim, SECOND)
    hub.start()


def _hold_claim(store: Store) -> None:
    with store.write() as transaction:
        transaction.execute(
            "UPDATE machines SET report_claim_id = ?, rules_claim_id = ?, "
            "report_claimed_at = '2026-11-10T12:00:00+00:00' WHERE name = ?",
            (CLAIM, CLAIM, SECOND),
        )


def _reports(hub: FixtureHub) -> tuple[MachineRuns, ...]:
    with (
        open_hub_store_for_reading(hub.layout) as store,
        store.read() as transaction,
    ):
        return all_machine_runs(transaction)


def _problem(hub: FixtureHub) -> object:
    with (
        open_hub_store_for_reading(hub.layout) as store,
        store.read() as transaction,
    ):
        row = transaction.execute(
            "SELECT report_problem FROM machines WHERE name = ?", (SECOND,)
        ).fetchone()
    return row[0]


def _completed(run_id: str) -> dict[str, object]:
    return {
        "run_id": run_id,
        "pipeline": "P6",
        "status": "completed",
        "working_directory": None,
        "checkpoint": None,
    }


def _lines(text: str) -> list[str]:
    return text.splitlines()


def _report(beta: ClientHome) -> int:
    done = beta.run(REPORT_MACHINE_COMMAND, CLAIM)
    assert done.out == "", "nobody reads an internal command's stdout"
    return done.code


def test_betas_runs_are_stored_on_the_hub_as_betas_own(hub: FixtureHub) -> None:
    _claim_for_beta(hub)
    beta = hub.clients[SECOND]
    beta.set_runs([_completed("run-on-beta")])

    assert _report(beta) == EXIT_OK

    (report,) = _reports(hub)
    assert report.machine == SECOND
    runs = RunsDocument.model_validate_json(report.document)
    assert [run.run_id for run in runs.completed_runs] == ["run-on-beta"]
    beta.set_runs([_completed("a-later-run")])
    assert _report(beta) == EXIT_OK, "superseded: the claim ended with the report"
    assert _reports(hub) == (report,)


def test_with_no_sq_the_hub_keeps_the_last_report_and_records_the_problem(
    hub: FixtureHub,
) -> None:
    _claim_for_beta(hub)
    beta = hub.clients[SECOND]
    beta.set_runs([_completed("run-on-beta")])
    assert _report(beta) == EXIT_OK
    kept = _reports(hub)
    _claim_for_beta(hub)
    (beta.home / "bin" / "sq").unlink()

    assert _report(beta) == EXIT_OK

    assert _reports(hub) == kept
    assert _problem(hub) == "`sq` was not found on PATH"


def test_a_hub_that_is_down_is_an_operational_error(hub: FixtureHub) -> None:
    hub.stop()

    done = hub.clients[SECOND].run(REPORT_MACHINE_COMMAND, CLAIM)

    assert done.code == EXIT_ERROR
    parts = sorted(line.split(" were not reported: ")[0] for line in _lines(done.err))
    assert parts == ["error: the rules", "error: the runs"]
