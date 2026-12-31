"""What a machine reads of an initiative's plan and its runs (slice 325, D4 and D5)."""

from __future__ import annotations

from pathlib import Path

import pytest
from cf_stub import MODE_ENV, CfMode
from git_repo import git, make_repo, merge_branch, switch

from amoeba.operations.mandate_plan import (
    Missing,
    MissingKind,
    NoPlan,
    PlanReport,
    PlanRun,
    PlanSlice,
    UnreadPart,
)
from amoeba.store.mandate_values import StepPhase
from operations.plan_rig import FailsFirst, PlanRig

DESIGN, TASKS, BUILD = StepPhase
NOTHING = (Missing(kind=MissingKind.NOTHING_WRITTEN),)


@pytest.fixture
def rig(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> PlanRig:
    return PlanRig(tmp_path, monkeypatch)


def _only(report: PlanReport) -> PlanSlice:
    assert report.unread == ()
    (found,) = report.slices
    return found


def _missing(found: PlanSlice, phase: StepPhase) -> list[tuple[str, tuple[str, ...]]]:
    return [(one.kind.value, one.names) for one in found.missing(phase)]


# --- the phases -------------------------------------------------------------------


def test_a_slice_with_nothing_written_is_asked_about_nothing(rig: PlanRig) -> None:
    rig.slice(100)

    found = _only(rig.gather())

    assert found.design == found.tasks == NOTHING
    assert _missing(found, BUILD) == [("tasks_open", ())]
    assert not found.over
    assert rig.cf_calls("build") == rig.cf_calls("validate") == []


def test_a_design_is_done_when_its_gate_opens_and_it_leaves_nothing_open(
    rig: PlanRig,
) -> None:
    stem = rig.slice(100, designed=True)

    found = _only(rig.gather())

    assert found.missing(DESIGN) == ()
    assert found.tasks == NOTHING
    assert [call.split()[2] for call in rig.cf_calls("build")] == ["5"]
    assert all(stem in call for call in rig.cf_calls("build"))


def test_a_refused_gate_and_open_decisions_are_both_told(rig: PlanRig) -> None:
    stem = rig.slice(100, designed=True, tasks=(0, 4))
    rig.refuse(5, stem, "verdict FAIL does not clear")
    rig.refuse(6, stem, "no review of the tasks")
    rig.leave_open(stem, "D3 — Who pays", "D5 — When")

    found = _only(rig.gather())

    assert _missing(found, DESIGN) == [
        ("open_decisions", ("D3 — Who pays", "D5 — When")),
        ("gate_refused", ("verdict FAIL does not clear",)),
    ]
    assert _missing(found, TASKS) == [("gate_refused", ("no review of the tasks",))]
    assert _missing(found, BUILD) == [("tasks_open", ("0 of 4",))]


def test_the_projects_own_gate_decides_whether_a_review_clears(rig: PlanRig) -> None:
    """``review: none`` and a threshold of ``pass`` with CONCERNS are Context Forge's to
    know: one opens the gate with no review, the other refuses it."""
    rig.slice(100, "No review", designed=True, tasks=(1, 2))
    strict = rig.slice(101, "Strict", designed=True)
    refusal = "verdict CONCERNS does not clear threshold 'pass' for slice 101"
    rig.refuse(5, strict, refusal)

    no_review, concerns = rig.gather().slices

    assert no_review.missing(DESIGN) == no_review.missing(TASKS) == ()
    assert _missing(concerns, DESIGN) == [("gate_refused", (refusal,))]


def test_a_task_file_with_no_tasks_is_no_task_breakdown(rig: PlanRig) -> None:
    rig.slice(100, designed=True, tasks=(0, 0))

    assert _only(rig.gather()).tasks == NOTHING


@pytest.mark.parametrize("status", ["deferred", "deprecated"])
def test_a_slice_that_is_set_aside_is_over_and_asked_nothing(
    rig: PlanRig, status: str
) -> None:
    rig.slice(100, status=status, designed=True)
    rig.branch("100-slice.slice-100")

    assert _only(rig.gather()).over
    assert rig.cf_calls("build") == rig.cf_calls("validate") == []


# --- the merge --------------------------------------------------------------------


def test_a_complete_slice_is_over_once_its_branch_is_merged(rig: PlanRig) -> None:
    rig.slice(100, status="complete", designed=True, tasks=(4, 4))
    rig.branch("100-slice.slice-100")
    rig.branch("1000-slice.another")

    # Its tasks are all checked on the branch, and the merge failed.
    before = _only(rig.gather())
    assert not before.over
    assert before.missing(DESIGN) == before.missing(TASKS) == ()
    assert _missing(before, BUILD) == [("not_merged", ("100-slice.slice-100",))]

    merge_branch(rig.repo, "100-slice.slice-100")
    assert _only(rig.gather()).over
    assert rig.cf_calls("build") == rig.cf_calls("validate") == []


def test_a_merged_slice_with_a_task_open_is_not_built(rig: PlanRig) -> None:
    rig.slice(100, status="in_progress", designed=True, tasks=(3, 4))
    rig.branch("100-slice.slice-100")
    merge_branch(rig.repo, "100-slice.slice-100")

    assert _missing(_only(rig.gather()), BUILD) == [("tasks_open", ("3 of 4",))]


def test_an_integration_branch_is_what_a_slice_is_merged_into(rig: PlanRig) -> None:
    rig.slice(100, status="complete", designed=True, tasks=(4, 4))
    git(rig.repo, "branch", "dev/one")
    rig.branch("100-slice.slice-100")
    switch(rig.repo, "dev/one")
    merge_branch(rig.repo, "100-slice.slice-100")
    switch(rig.repo, "main")

    assert not _only(rig.gather()).over

    rig.target("dev/one")
    assert _only(rig.gather()).over


def test_a_target_that_is_not_there_is_a_plan_that_cannot_be_read(
    rig: PlanRig,
) -> None:
    rig.slice(100)
    rig.target("dev/gone")

    (unread,) = rig.gather().unread

    assert unread.part is UnreadPart.PLAN
    assert "for-each-ref" in unread.detail


# --- the plan ---------------------------------------------------------------------


def test_slices_come_by_number_and_an_entry_with_none_by_its_name(
    rig: PlanRig,
) -> None:
    rig.slice(102)
    rig.slice(1, "Tidy up")
    rig.slice(2, "Tidied up", status="complete")
    rig.slice(100)

    report = rig.gather()

    assert [one.number for one in report.slices] == [100, 102]
    # Nothing has to be started for one that is complete.
    assert report.unnumbered == ("Tidy up",)


def test_an_initiative_with_no_slice_plan_is_told_from_one_that_is_not_there(
    rig: PlanRig,
) -> None:
    initiatives = rig.plan_dir / "initiatives.json"

    initiatives.write_text(
        '[{"index": 100, "name": "Notes", "isChecked": false}]', encoding="utf-8"
    )
    assert rig.gather() == PlanReport(initiative=100, no_plan=NoPlan.NO_SLICE_PLAN)

    initiatives.write_text("[]", encoding="utf-8")
    assert rig.gather().no_plan is NoPlan.NO_SUCH_INITIATIVE


# --- the runs ---------------------------------------------------------------------


def test_the_runs_are_those_of_the_initiative_that_are_not_completed(
    rig: PlanRig,
) -> None:
    rig.slice(100, "First", designed=True)
    rig.slice(101)
    rig.list_runs(
        rig.run("by-number", slice="100"),
        rig.run("by-name", slice="first", status="failed"),
        rig.run("by-stem", slice="100-slice.first", status="paused", kind="other"),
        rig.run("by-words", slice="Slice 101", status="paused", kind="usage_limit"),
        rig.run("of-the-plan", plan="100"),
        rig.run("another-slice", slice="200"),
        rig.run("another-plan", plan="200"),
        rig.run("of-nothing"),
        rig.run("done", slice="100", status="completed"),
    )

    runs = rig.gather().runs

    assert [(one.run_id, one.slice, one.plan) for one in runs] == [
        ("by-number", 100, None),
        ("by-name", 100, None),
        ("by-stem", 100, None),
        ("by-words", 101, None),
        ("of-the-plan", None, 100),
    ]
    assert runs[0].liveness == "live"
    assert [one.pause for one in runs] == [None, None, "other", "usage_limit", None]


def test_the_run_that_is_named_is_sent_however_it_stands(rig: PlanRig) -> None:
    rig.slice(100)
    done = rig.run("mine", slice="100", status="completed")
    rig.list_runs(done, rig.run("elsewhere", status="failed", directory=Path("/gone")))

    assert rig.gather(named_run="mine").runs == (
        PlanRun(run_id="mine", slice=100, plan=None, status="completed"),
    )
    assert [one.run_id for one in rig.gather(named_run="elsewhere").runs] == [
        "elsewhere"
    ]
    assert rig.gather(named_run="never-started").runs == ()


def test_a_run_counts_in_any_worktree_of_the_repo_and_in_no_other_repo(
    rig: PlanRig, tmp_path: Path
) -> None:
    rig.slice(100)
    git(rig.repo, "worktree", "add", "-q", "-b", "side", str(tmp_path / "side"))
    other = make_repo(tmp_path / "other")
    rig.list_runs(
        rig.run("beside", slice="100", directory=tmp_path / "side"),
        rig.run("of-another-repo", slice="100", directory=other),
        rig.run("in-no-repo", slice="100", directory=tmp_path),
        rig.run("in-a-place-that-is-gone", slice="100", directory=tmp_path / "gone"),
        {**rig.run("nowhere", slice="100"), "working_directory": None},
    )

    assert [one.run_id for one in rig.gather().runs] == ["beside"]


# --- what cannot be read ----------------------------------------------------------


@pytest.mark.parametrize("word", ["slices", "tasks", "config", "build", "validate"])
def test_a_read_that_fails_once_is_made_again(rig: PlanRig, word: str) -> None:
    rig.slice(100, designed=True, tasks=(0, 4))
    whole = rig.gather()

    assert rig.gather(cf_run=FailsFirst(word, 1)) == whole


@pytest.mark.parametrize("word", ["slices", "tasks", "config", "build", "validate"])
def test_a_read_that_fails_twice_is_named(rig: PlanRig, word: str) -> None:
    rig.slice(100, designed=True)

    report = rig.gather(cf_run=FailsFirst(word, 2))

    (unread,) = report.unread
    assert unread.part is UnreadPart.PLAN
    assert word in unread.detail
    assert "cf: out of order" in unread.detail
    assert report.slices == ()


def test_the_run_list_failing_twice_is_named_and_the_plan_is_there(
    rig: PlanRig,
) -> None:
    rig.slice(100)
    rig.list_runs(exit_code=1)

    report = rig.gather()

    (unread,) = report.unread
    assert unread.part is UnreadPart.RUNS
    assert "sq runs list" in unread.detail
    assert [one.number for one in report.slices] == [100]


def test_a_time_limit_that_is_over_ends_the_read(rig: PlanRig) -> None:
    rig.slice(100)
    times = iter([0.0])
    rig.clock = lambda: next(times, 31.0)

    (unread,) = rig.gather(seconds=30.0).unread

    assert unread.part is UnreadPart.PLAN
    assert "30 s" in unread.detail
    assert rig.cf_calls("list") == []


def test_a_call_that_hangs_is_ended_with_the_time(
    rig: PlanRig, monkeypatch: pytest.MonkeyPatch
) -> None:
    rig.slice(100)
    monkeypatch.setenv(MODE_ENV, CfMode.SLEEP.value)

    (unread,) = rig.gather(seconds=1.0).unread

    assert "timed out" in unread.detail
