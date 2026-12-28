"""``amoeba report-machine`` sends the rules files beside the runs, and neither part
stops the other (slice 385, D3)."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from collections.abc import Callable, Iterator, Sequence
from dataclasses import replace
from datetime import timedelta
from functools import partial
from pathlib import Path
from typing import Any

import pytest
from committed_files.rules_reads_support import build_repo
from hub_clients import BIN_DIRECTORY
from hub_fixture import COMMAND_TIMEOUT_SECONDS
from live_environment import process_environment
from process_containment import contained_popen
from user_configs import user_config

from amoeba.cli import report_machine_command
from amoeba.cli.exit_codes import EXIT_ERROR, EXIT_OK
from amoeba.operations import rules_gather
from amoeba.operations.rules_document import (
    CheckoutRules,
    RulesCheckout,
    RulesDocument,
    RulesFile,
)
from amoeba.operations.steps.models import RULES_TO_READ
from amoeba.operations.work_start import REPORT_MACHINE_COMMAND
from amoeba.store.machine_runs import report_due
from amoeba.store.machines import acting_machine_id
from amoeba.store.store import Store
from amoeba.wire.times import DoorTimes
from amoeba.wiring_door import steps_for
from cli.report_rules_support import (
    ALONE,
    CLAIM,
    JOINED,
    ReportingMachine,
    reporting_machine,
)

BOTH = pytest.mark.parametrize("machine", [ALONE, JOINED], indirect=True)
ON_A_HUB = pytest.mark.parametrize("machine", [JOINED], indirect=True)
ON_ITS_OWN = pytest.mark.parametrize("machine", [ALONE], indirect=True)
INTERVAL = user_config().machine_report_seconds
#: Python's own exit code for an exception nothing caught.
EXIT_TRACEBACK = 1
RULES_LOST = "error: the rules were not reported: "

#: The real command with a gather of the rules that breaks.
WITH_A_BROKEN_GATHER = """
import sys
from amoeba.cli import report_machine_command
from amoeba.cli.main import main

def broken(*arguments):
    raise RuntimeError("a bug in the gather")

report_machine_command.gather_rules = broken
sys.exit(main(sys.argv[1:]))
"""

type Gather = Callable[..., RulesDocument]


@pytest.fixture
def machine(
    request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[ReportingMachine]:
    """A machine with one checkout, whose rules are ``CLAUDE.md`` and its import."""
    files = {"rules/style.md": "# Style\n", "CLAUDE.md": "# Rules\n\n@rules/style.md\n"}
    repo = build_repo(tmp_path / "repo", files)
    with reporting_machine(request.param, tmp_path, monkeypatch) as reporting:
        reporting.checkout(repo, "CLAUDE.md")
        reporting.claim()
        yield reporting


FILES = [["CLAUDE.md", "rules/style.md"]]


def _gather_with(monkeypatch: pytest.MonkeyPatch, gather: Gather) -> None:
    monkeypatch.setattr(report_machine_command, "gather_rules", gather)


def _refused_document(checkouts: Sequence[RulesCheckout], *_: Any) -> RulesDocument:
    """A document whose one file has a time that is no time."""
    file = RulesFile.model_construct(path="a.md", chars=1, changed_at="yesterday")
    read = CheckoutRules.model_construct(
        checkout_id=checkouts[0].checkout_id, target="main", commit="c1", files=(file,)
    )
    return RulesDocument.model_construct(checkouts=(read,))


@BOTH
def test_both_parts_are_stored(
    machine: ReportingMachine, capsys: pytest.CaptureFixture[str]
) -> None:
    assert machine.report() == EXIT_OK

    assert machine.listed() == FILES
    assert machine.has_runs()
    assert capsys.readouterr() == ("", "")

    assert machine.report() == EXIT_OK, "both superseded: the claim ended"


@BOTH
def test_the_rules_are_sent_when_the_runs_are_superseded(
    machine: ReportingMachine,
) -> None:
    machine.claim(runs=False)

    assert machine.report() == EXIT_OK

    assert machine.listed() == FILES
    assert not machine.has_runs()


@BOTH
def test_the_rules_are_sent_when_there_is_no_sq(machine: ReportingMachine) -> None:
    (machine.home / BIN_DIRECTORY / "sq").unlink()

    assert machine.report() == EXIT_OK

    assert machine.listed() == FILES
    assert not machine.has_runs()


@ON_ITS_OWN
def test_a_cf_that_hangs_ends_at_the_limit_and_the_report_is_still_sent(
    machine: ReportingMachine, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(rules_gather, "RULES_READ_SECONDS", 0.5)
    stub = machine.home / BIN_DIRECTORY / "cf"
    stub.write_text("#!/bin/sh\nexec sleep 30\n", encoding="utf-8")

    began = time.monotonic()
    assert machine.report() == EXIT_OK
    assert time.monotonic() - began < 20, "it did not wait for the hanging command"

    document = machine.rules()
    assert document is not None
    ((problem, files),) = [(c.problem, c.files) for c in document.checkouts]
    assert files == ()
    assert problem is not None
    assert "seconds for all checkouts ran out: `cf config get" in problem


@ON_A_HUB
def test_a_hub_that_stops_before_the_rules_are_sent_keeps_the_last_report(
    machine: ReportingMachine,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert machine.report() == EXIT_OK
    kept = machine.rules()
    claimed_at = machine.claim()
    hub = machine.hub
    assert hub is not None
    runs_ended = report_machine_command.report_machine
    stored: list[object] = []

    def record_the_runs(*arguments: Any) -> object:
        stored.append(runs_ended(*arguments))
        return stored[0]

    def stop_after_the_runs(*arguments: Any) -> RulesDocument:
        while not stored:
            time.sleep(0.01)
        hub.stop()
        return rules_gather.gather_rules(*arguments)

    monkeypatch.setattr(report_machine_command, "report_machine", record_the_runs)
    _gather_with(monkeypatch, stop_after_the_runs)
    quick = DoorTimes(retry_seconds=1.0)
    monkeypatch.setattr(
        report_machine_command, "steps_for", partial(steps_for, times=quick)
    )

    assert machine.report() == EXIT_ERROR

    (line,) = capsys.readouterr().err.splitlines()
    assert line.startswith(f"{RULES_LOST}HubUnreachableError: ")
    assert machine.rules() == kept
    due: list[bool] = []

    def ask(store: Store) -> None:
        with store.read() as transaction:
            for after in (INTERVAL - 1, INTERVAL):
                now = claimed_at + timedelta(seconds=after)
                machine_id = acting_machine_id(transaction)
                due.append(report_due(transaction, machine_id, now, INTERVAL))

    # The report stored first is moved back, as if it were an interval older.
    with hub.seeded_store(machine.name) as store, store.write() as transaction:
        transaction.execute("UPDATE machine_rules SET reported_at = '2026-01-01'")
    hub.seed(ask, machine.name)
    assert due == [False, True]


@ON_A_HUB
def test_an_older_hub_takes_the_runs_and_refuses_the_rules(
    machine: ReportingMachine,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    unknown = replace(RULES_TO_READ, name="a_step_the_hub_does_not_know")
    monkeypatch.setattr(report_machine_command, "RULES_TO_READ", unknown)

    assert machine.report() == EXIT_ERROR

    (line,) = capsys.readouterr().err.splitlines()
    assert line.startswith(f"{RULES_LOST}HubRefusedError: ")
    assert "a_step_the_hub_does_not_know" in line
    assert machine.has_runs()
    assert machine.rules() is None


@BOTH
def test_a_document_the_step_refuses_leaves_the_last_report(
    machine: ReportingMachine,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert machine.report() == EXIT_OK
    machine.claim()
    _gather_with(monkeypatch, _refused_document)

    assert machine.report() == EXIT_ERROR

    (line,) = capsys.readouterr().err.splitlines()
    assert line.startswith(RULES_LOST)
    assert "changed_at" in line
    assert "yesterday" not in line, "no value of the document is quoted"
    assert machine.listed() == FILES


@BOTH
def test_a_bug_in_the_gather_is_a_traceback_and_the_runs_are_stored(
    machine: ReportingMachine,
) -> None:
    child = contained_popen(
        [sys.executable, "-c", WITH_A_BROKEN_GATHER, REPORT_MACHINE_COMMAND, CLAIM],
        env=process_environment(os.environ, AMOEBA_HOME=str(machine.home)),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    out, err = child.communicate(timeout=COMMAND_TIMEOUT_SECONDS)

    assert (child.returncode, out) == (EXIT_TRACEBACK, "")
    assert err.startswith("Traceback (most recent call last):")
    assert "RuntimeError: a bug in the gather" in err
    assert machine.has_runs()
    assert machine.rules() is None


@ON_ITS_OWN
def test_a_bug_in_each_part_is_shown_with_the_others(
    machine: ReportingMachine, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken_runs(*_: object) -> object:
        raise LookupError("a bug in the runs")

    def broken_rules(*_: object) -> RulesDocument:
        raise RuntimeError("a bug in the gather")

    monkeypatch.setattr(report_machine_command, "report_machine", broken_runs)
    _gather_with(monkeypatch, broken_rules)

    with pytest.raises(RuntimeError, match="a bug in the gather") as raised:
        machine.report()

    assert isinstance(raised.value.__context__, LookupError)
