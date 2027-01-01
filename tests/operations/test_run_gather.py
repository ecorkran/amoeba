"""``gather_runs``: the client part's read of the machine's runs (slice 261, 12.1)."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

import pytest
from fake_sq import RUN_FILE, SQUADRON_FIXTURES
from store.question_support import NOW

from amoeba.operations import run_lookups
from amoeba.operations.calls_log import append_call, result_entry
from amoeba.operations.runs_document import (
    COMPLETED_STATUS,
    PAUSED_STATUS,
    LookupKind,
)
from amoeba.store.sql_machine_runs import LIVE, RUNNING_STATUS
from amoeba.upstream.squadron.run_list import COMPLETED_STATUS as LIST_COMPLETED_STATUS
from amoeba.upstream.squadron.run_list import LIVE as LIST_LIVE
from amoeba.upstream.squadron.run_list import PAUSED_STATUS as LIST_PAUSED_STATUS
from amoeba.upstream.squadron.run_list import RUNNING_STATUS as LIST_RUNNING_STATUS
from amoeba.upstream.squadron.run_list import RunListProblem
from operations.run_gather_rig import GatherRunsRig, make_directories
from operations.status_support import CfAnswer, FakeCf, in_directory, recorded_run

PAUSED = "demo-pause-1"
RUNNING = "run-20261111-p6-fe470d63"
FAILED = "run-20261110-p6-9ea18232"
COMPLETED = "run-20261106-tasks-plan-711d0fe6"
CF_ID = "cf-forge"


@pytest.fixture
def rig(tmp_path: Path) -> GatherRunsRig:
    return GatherRunsRig(tmp_path)


def test_each_kind_of_run_and_lookup_is_in_the_document(
    tmp_path: Path, rig: GatherRunsRig
) -> None:
    forge, other = make_directories(tmp_path, "forge", "other")
    rig.write_run_file(PAUSED)
    append_call(
        rig.calls_dir,
        result_entry(PAUSED, forge, "skipped", "settled", None, NOW),
        NOW,
    )
    listing = [
        in_directory(recorded_run(PAUSED), forge),
        in_directory(recorded_run(RUNNING), other),
        in_directory(recorded_run(FAILED), None),
        in_directory(
            recorded_run("run-20261105-effort-compact-acbbe8e8"), tmp_path / "gone"
        ),
        recorded_run(COMPLETED),
    ]
    cf = FakeCf({forge: CF_ID, other: CfAnswer.NOT_A_PROJECT})

    document = rig.gather(listing, cf)

    by_id = {run.run_id: run for run in document.open_runs}
    paused = by_id[PAUSED]
    assert (paused.lookup.kind, paused.lookup.project_id) == (
        LookupKind.PROJECT,
        CF_ID,
    )
    assert paused.run_file is not None
    assert paused.run_file.execution_mode in {"sdk", "prompt-only"}
    assert paused.last_call is not None
    assert (paused.last_call.outcome, paused.last_call.reason) == ("skipped", "settled")
    assert by_id[RUNNING].lookup.kind is LookupKind.NOT_A_PROJECT
    assert by_id[FAILED].lookup.kind is LookupKind.NO_DIRECTORY
    gone = by_id["run-20261105-effort-compact-acbbe8e8"]
    assert gone.lookup.kind is LookupKind.DIRECTORY_MISSING
    assert [(run.run_id, run.status) for run in document.completed_runs] == [
        (COMPLETED, "completed")
    ]
    assert document.open_runs[0].run_id == PAUSED, "paused runs come first"
    assert sorted(cf.calls) == sorted([forge, other])


def test_a_run_started_through_a_link_is_sent_with_the_real_directory(
    tmp_path: Path, rig: GatherRunsRig
) -> None:
    (checkout,) = make_directories(tmp_path, "checkout")
    link = tmp_path / "link"
    link.symlink_to(checkout)
    run_file = json.loads((SQUADRON_FIXTURES / RUN_FILE).read_text(encoding="utf-8"))
    run_file["working_directory"] = str(link)
    (rig.runs_dir / f"{PAUSED}.json").write_text(json.dumps(run_file), encoding="utf-8")

    document = rig.gather(
        [in_directory(recorded_run(PAUSED), link)], FakeCf({link: CF_ID})
    )

    [run] = document.open_runs
    assert run.working_directory == str(checkout.resolve())
    assert run.run_file is not None
    assert run.run_file.working_directory == str(checkout.resolve())
    assert run.lookup.project_id == CF_ID


def test_a_directory_is_looked_up_once_for_all_its_runs(
    tmp_path: Path, rig: GatherRunsRig
) -> None:
    (forge,) = make_directories(tmp_path, "forge")
    rig.write_run_file(PAUSED)
    listing = [
        in_directory(recorded_run(PAUSED), forge),
        in_directory(recorded_run(RUNNING), forge),
    ]
    cf = FakeCf({forge: CF_ID})

    rig.gather(listing, cf)

    assert cf.calls == [forge]


def test_a_failed_lookup_and_a_missing_run_file_are_values(
    tmp_path: Path, rig: GatherRunsRig
) -> None:
    (forge,) = make_directories(tmp_path, "forge")
    listing = [in_directory(recorded_run(PAUSED), forge)]

    document = rig.gather(listing, FakeCf({forge: CfAnswer.FAILS}))

    (paused,) = document.open_runs
    assert paused.lookup.kind is LookupKind.FAILED
    assert paused.lookup.detail
    assert paused.run_file is None
    assert paused.run_file_problem is not None
    assert "does not exist" in paused.run_file_problem


def test_an_answering_scratch_run_is_left_out_with_no_cf_call(
    tmp_path: Path, rig: GatherRunsRig
) -> None:
    scratch_run = rig.scratch / "answering-1"
    scratch_run.mkdir()
    listing = [in_directory(recorded_run(PAUSED), scratch_run)]
    cf = FakeCf({})

    document = rig.gather(listing, cf)

    assert document.open_runs == ()
    assert cf.calls == []


def test_a_listing_problem_is_the_whole_document(rig: GatherRunsRig) -> None:
    document = rig.gather(RunListProblem("`sq` was not found on PATH"), FakeCf({}))

    assert document.listing_problem == "`sq` was not found on PATH"
    assert (document.open_runs, document.completed_runs) == ((), ())


def test_calls_log_problems_are_listed_once(tmp_path: Path, rig: GatherRunsRig) -> None:
    (forge,) = make_directories(tmp_path, "forge")
    rig.write_run_file(PAUSED)
    rig.calls_dir.mkdir()
    (rig.calls_dir / "2026-11-22.jsonl").write_text("not json\n", encoding="utf-8")

    document = rig.gather(
        [in_directory(recorded_run(PAUSED), forge)], FakeCf({forge: CF_ID})
    )

    assert len(document.call_problems) == 1


def test_once_the_gather_time_is_spent_the_remaining_directories_say_so(
    tmp_path: Path, rig: GatherRunsRig, monkeypatch: pytest.MonkeyPatch
) -> None:
    first, second, third = make_directories(tmp_path, "one", "two", "three")
    for run_id in (PAUSED, "demo-push-3", "amoeba-20261110T150234Z-8bf24f09cfbb"):
        rig.write_run_file(run_id)
    monkeypatch.setattr(run_lookups, "RUNS_GATHER_SECONDS", 15.0)
    answers = FakeCf({first: CF_ID, second: CF_ID, third: CF_ID})

    def slow(argv: Sequence[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        rig.time += 10.0  # each `cf get` takes ten seconds
        return answers(argv, **kwargs)

    listing = [
        in_directory(recorded_run(PAUSED), first),
        in_directory(recorded_run("demo-push-3"), second),
        in_directory(recorded_run("amoeba-20261110T150234Z-8bf24f09cfbb"), third),
    ]

    # One worker, so each lookup starts after the one before it has taken its time.
    document = rig.gather(listing, slow, workers=1)

    kinds = [run.lookup.kind for run in document.open_runs]
    assert kinds == [LookupKind.PROJECT, LookupKind.PROJECT, LookupKind.FAILED]
    ran_out = document.open_runs[2].lookup.detail
    assert ran_out is not None and "ran out" in ran_out
    assert answers.calls == [first, second]


def test_a_missing_directory_is_recorded_with_no_cf_call(
    tmp_path: Path, rig: GatherRunsRig
) -> None:
    cf = FakeCf({})

    document = rig.gather(
        [in_directory(recorded_run(RUNNING), tmp_path / "removed-worktree")], cf
    )

    assert document.open_runs[0].lookup.kind is LookupKind.DIRECTORY_MISSING
    assert cf.calls == []


def test_the_documents_status_names_are_squadrons() -> None:
    """``runs_document`` may not import ``upstream``, so it names the paused status
    itself; this pins it to the listing reader's."""
    assert PAUSED_STATUS == LIST_PAUSED_STATUS
    assert COMPLETED_STATUS == LIST_COMPLETED_STATUS


def test_the_stores_words_for_a_run_that_goes_are_squadrons() -> None:
    assert (RUNNING_STATUS, LIVE) == (LIST_RUNNING_STATUS, LIST_LIVE)


def test_an_open_run_the_listing_lacks_is_absent_only_when_its_file_is_gone(
    rig: GatherRunsRig,
) -> None:
    rig.write_run_file("has-a-file")
    shown = in_directory(recorded_run(RUNNING), Path("/work/anywhere"))

    document = rig.gather(
        [shown],
        FakeCf({}),
        open_run_ids=("has-a-file", "no-file", shown.run_id),
    )

    # The listing's run is shown, and a run with a file is still Squadron's (262 D9).
    assert document.absent_runs == ("no-file",)


def test_no_open_run_ids_report_none_absent(rig: GatherRunsRig) -> None:
    assert rig.gather([], FakeCf({})).absent_runs == ()


def test_a_running_run_says_whether_its_process_is_there(rig: GatherRunsRig) -> None:
    place = Path("/work/anywhere")
    lost = replace(in_directory(recorded_run(RUNNING), place), liveness="orphaned")
    old = in_directory(recorded_run(FAILED), place)

    document = rig.gather([lost, old], FakeCf({}))

    assert [run.liveness for run in document.open_runs] == ["orphaned", None]
