"""Whose a paused run is, by the reporting machine's own checkouts (slice 383, D2)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from store.question_support import MEMBER_ID, OTHER_MEMBER_ID

from amoeba.operations.needs_you_models import NeedsYouEntry, NeedsYouKind
from amoeba.operations.needs_you_runs import (
    MachinePauses,
    place_paused,
    read_reports,
    unplaced_entry,
)
from amoeba.operations.runs_document import LookupKind, RunLookup
from amoeba.operations.shown_commands import prune_run_command, status_command
from amoeba.store.machines import ActingMachine
from amoeba.upstream.squadron.checkpoint_kind import CheckpointKind
from operations.needs_you_rig import (
    DIRECTORY,
    PAUSED_AT,
    has_checkout,
    in_project,
    paused_run,
    reports,
)
from operations.work_support import Rig, open_rig


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        has_checkout(opened, opened.beta)
        yield opened


def _placed(rig: Rig, machine: ActingMachine) -> MachinePauses:
    with rig.store.read() as transaction:
        report = read_reports(transaction)[machine.machine_id]
        return place_paused(transaction, report)


def _unplaced(rig: Rig) -> NeedsYouEntry:
    pauses = _placed(rig, rig.beta)
    assert pauses.placed == ()
    (run,) = pauses.unplaced
    return unplaced_entry(pauses.machine, run)


def test_a_run_is_placed_by_the_checkout_on_its_own_machine(rig: Rig) -> None:
    has_checkout(rig, rig.local, member_id=OTHER_MEMBER_ID, cf_id="cf-on-local")
    reports(rig, rig.beta, paused_run("on-beta"))
    reports(rig, rig.local, paused_run("on-local", lookup=in_project("cf-on-local")))

    placed = [
        (pauses.machine, run.run.run_id, run.member.project_id)
        for pauses in (_placed(rig, rig.beta), _placed(rig, rig.local))
        for run in pauses.placed
    ]

    assert placed == [
        ("beta", "on-beta", MEMBER_ID),
        ("local", "on-local", OTHER_MEMBER_ID),
    ]


@pytest.mark.parametrize(
    "lookup",
    [in_project("cf-of-nobody"), RunLookup(kind=LookupKind.NOT_A_PROJECT)],
)
def test_a_run_in_no_members_project_is_left_out(rig: Rig, lookup: RunLookup) -> None:
    reports(rig, rig.beta, paused_run(lookup=lookup))

    pauses = _placed(rig, rig.beta)

    assert (pauses.placed, pauses.unplaced) == ((), ())


def test_only_a_paused_run_is_placed(rig: Rig) -> None:
    running = paused_run().model_copy(update={"status": "running"})
    reports(rig, rig.beta, running)

    assert _placed(rig, rig.beta).placed == ()


def test_a_run_whose_directory_is_gone_has_no_member_and_can_be_pruned(
    rig: Rig,
) -> None:
    gone = RunLookup(kind=LookupKind.DIRECTORY_MISSING)
    reports(rig, rig.beta, paused_run(lookup=gone))

    entry = _unplaced(rig)

    assert entry.kind is NeedsYouKind.PAUSED_RUN
    assert (entry.member, entry.programs) == (None, ())
    assert (entry.machine, entry.run_on) == ("beta", "beta")
    assert entry.commands == (prune_run_command("run-1"),)
    assert entry.text == "Which color?"
    assert entry.since is not None
    assert entry.since.isoformat() == PAUSED_AT
    assert entry.run is not None
    assert entry.run.directory == DIRECTORY
    assert entry.run.problem == "its directory is gone"


def test_a_run_with_no_directory_can_be_pruned(rig: Rig) -> None:
    lookup = RunLookup(kind=LookupKind.NO_DIRECTORY)
    run = paused_run(
        directory=None,
        lookup=lookup,
        kind=CheckpointKind.LOOP_EXHAUSTED,
        stopped_because="three rounds failed",
    )
    reports(rig, rig.beta, run)

    entry = _unplaced(rig)

    assert entry.commands == (prune_run_command("run-1"),)
    assert entry.text == "three rounds failed"
    assert entry.run is not None
    assert entry.run.directory is None
    assert entry.run.checkpoint_kind == CheckpointKind.LOOP_EXHAUSTED
    assert entry.run.problem == "Squadron recorded no directory for it"


def test_a_run_whose_lookup_failed_is_looked_up_again_by_status(rig: Rig) -> None:
    lookup = RunLookup(kind=LookupKind.FAILED, detail="cf timed out")
    reports(rig, rig.beta, paused_run(lookup=lookup))

    entry = _unplaced(rig)

    assert entry.commands == (status_command(),)
    assert entry.run_on == "beta"
    assert entry.run is not None
    assert entry.run.problem is not None
    assert entry.run.problem.endswith(": cf timed out")


@pytest.mark.parametrize("paused_at", [None, "yesterday", "2026-11-10T09:00:00"])
def test_a_pause_with_no_usable_time_has_no_since(
    rig: Rig, paused_at: str | None
) -> None:
    gone = RunLookup(kind=LookupKind.DIRECTORY_MISSING)
    reports(rig, rig.beta, paused_run(lookup=gone, paused_at=paused_at))

    entry = _unplaced(rig)

    assert entry.since is None
    assert entry.run is not None
    assert entry.run.paused_at == paused_at
