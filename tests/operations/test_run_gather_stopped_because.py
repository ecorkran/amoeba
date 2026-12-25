"""Why each paused run stopped, in the runs document (slice 383, D2)."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest
from fake_sq import BLOCKED_RUN_FILE

from amoeba.operations.runs_document import OpenRun, runs_to_document
from amoeba.upstream.squadron.run_list import ListedRun
from operations.run_gather_rig import GatherRunsRig, make_directories
from operations.status_support import CfAnswer, FakeCf, in_directory, recorded_run

BLOCKED = "run-20261105-p6-7dc230a3"
QUESTION = "demo-pause-1"


@pytest.fixture
def rig(tmp_path: Path) -> GatherRunsRig:
    return GatherRunsRig(tmp_path)


def _gathered(tmp_path: Path, rig: GatherRunsRig, listed: ListedRun) -> OpenRun:
    (forge,) = make_directories(tmp_path, "forge")
    cf = FakeCf({forge: CfAnswer.NOT_A_PROJECT})
    (run,) = rig.gather([in_directory(listed, forge)], cf).open_runs
    return run


def test_a_blocked_run_has_the_run_files_reason_not_the_listings(
    tmp_path: Path, rig: GatherRunsRig
) -> None:
    rig.write_run_file(BLOCKED, BLOCKED_RUN_FILE)
    listed = recorded_run(BLOCKED)
    assert listed.checkpoint is not None
    assert listed.checkpoint.reason == "checkpoint"

    run = _gathered(tmp_path, rig, listed)

    assert run.stopped_because is not None
    assert "The note service API key is missing" in run.stopped_because


def test_a_blocked_run_with_an_unreadable_file_has_the_problem_and_no_reason(
    tmp_path: Path, rig: GatherRunsRig
) -> None:
    run = _gathered(tmp_path, rig, recorded_run(BLOCKED))

    assert run.stopped_because is None
    assert run.run_file_problem is not None
    assert "does not exist" in run.run_file_problem


def test_a_run_of_another_kind_has_the_listings_reason(
    tmp_path: Path, rig: GatherRunsRig
) -> None:
    rig.write_run_file(QUESTION)
    listed = recorded_run(QUESTION)
    assert listed.checkpoint is not None
    checkpoint = replace(listed.checkpoint, kind="loop_exhausted", reason="3 rounds")

    run = _gathered(tmp_path, rig, replace(listed, checkpoint=checkpoint))

    assert run.stopped_because == "3 rounds"


def test_a_document_stored_before_the_field_reads_with_no_reason(
    tmp_path: Path, rig: GatherRunsRig
) -> None:
    rig.write_run_file(BLOCKED, BLOCKED_RUN_FILE)
    run = _gathered(tmp_path, rig, recorded_run(BLOCKED))
    stored = json.loads(run.model_dump_json())
    del stored["stopped_because"]

    assert OpenRun.model_validate(stored).stopped_because is None


def test_the_reason_travels_in_the_document(tmp_path: Path, rig: GatherRunsRig) -> None:
    rig.write_run_file(BLOCKED, BLOCKED_RUN_FILE)
    (forge,) = make_directories(tmp_path, "forge")
    cf = FakeCf({forge: CfAnswer.NOT_A_PROJECT})

    document = rig.gather([in_directory(recorded_run(BLOCKED), forge)], cf)

    (sent,) = json.loads(json.dumps(runs_to_document(document)))["open_runs"]
    assert "API key is missing" in sent["stopped_because"]
