"""Which paused runs ``needs_you`` lists, and with what (slice 383, D2).

Each test stores a machine's report and reads the whole result, so what is asserted is
what a terminal, a tool and the page show.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fake_sq import BLOCKED_RUN_FILE
from store.question_support import MEMBER_ID, insert_held_row

from amoeba.operations.dismiss import DismissOutcome
from amoeba.operations.needs_you_models import NeedsYouEntry, NeedsYouKind
from amoeba.operations.runs_document import (
    RUNS_DOCUMENT_MAX_BYTES,
    LeftOut,
    LookupKind,
    RunLookup,
    RunsDocument,
    build_runs_document,
)
from amoeba.operations.shown_commands import (
    handle_pause_command,
    prune_run_command,
    resume_run_command,
)
from amoeba.store.models import QuestionKey
from amoeba.store.vocabulary import ResumeOutcome
from amoeba.upstream.squadron.checkpoint_kind import CheckpointKind
from amoeba.upstream.squadron.run_file import ExecutionMode
from operations.dismiss_support import dismiss_from_cli
from operations.needs_you_rig import (
    CF_ID,
    DIRECTORY,
    PAUSED_AT,
    answer_it,
    entries_in,
    has_checkout,
    machine_in,
    paused_run,
    remove_the_machine,
    reports,
    reports_text,
    wait_on_pm,
)
from operations.run_gather_rig import GatherRunsRig, make_directories
from operations.status_support import FakeCf, in_directory, recorded_run
from operations.work_support import Rig, open_rig

KEY = QuestionKey("run-1", PAUSED_AT)
RESUME_OR_PRUNE = (
    resume_run_command(Path(DIRECTORY), "run-1"),
    prune_run_command("run-1"),
)
UNREADABLE = "run file of run-1 is not JSON"
BLOCKED_RUN = "run-20261105-p6-7dc230a3"


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store:
        has_checkout(opened, opened.beta)
        yield opened


def _only(rig: Rig) -> NeedsYouEntry:
    (entry,) = entries_in(rig)
    return entry


# --- the rows of D2's first table ---------------------------------------------------


@pytest.mark.parametrize(
    "kind",
    [
        CheckpointKind.AWAITS_HUMAN,
        CheckpointKind.INTERACTIVE_CHECKPOINT,
        CheckpointKind.LOOP_EXHAUSTED,
        CheckpointKind.USAGE_LIMIT,
        "a_kind_from_next_year",
    ],
)
def test_another_checkpoint_is_listed_with_squadrons_word(rig: Rig, kind: str) -> None:
    run = paused_run(kind=kind, question=None, stopped_because="it stopped")
    reports(rig, rig.beta, run)

    entry = _only(rig)

    assert entry.kind is NeedsYouKind.PAUSED_RUN
    assert entry.commands == RESUME_OR_PRUNE
    assert (entry.machine, entry.run_on) == ("beta", "beta")
    assert entry.member is not None
    assert entry.member.id == MEMBER_ID
    assert entry.programs == ("demo",)
    assert entry.text == "it stopped"
    assert entry.run is not None
    assert entry.run.checkpoint_kind == kind
    assert entry.run.pipeline == "slice"
    assert entry.run.directory == DIRECTORY
    assert entry.run.problem is None


def test_an_agents_question_with_no_text_is_listed(rig: Rig) -> None:
    reports(rig, rig.beta, paused_run(question=None))

    entry = _only(rig)

    assert entry.commands == RESUME_OR_PRUNE
    assert entry.text is None


def test_an_unhandled_question_is_listed_with_its_text(rig: Rig) -> None:
    reports(rig, rig.beta, paused_run(stopped_because="checkpoint"))

    entry = _only(rig)

    assert entry.commands == (handle_pause_command("run-1", Path(DIRECTORY)),)
    assert entry.text == "Which color?"


def test_an_unreadable_run_file_is_listed_beside_the_others(rig: Rig) -> None:
    reports(
        rig,
        rig.beta,
        paused_run(run_file_problem=UNREADABLE),
        paused_run("run-2", question="Which size?"),
    )

    first, second = entries_in(rig)

    assert first.commands == RESUME_OR_PRUNE
    assert first.text == "Which color?"
    assert first.run is not None
    assert first.run.problem == UNREADABLE
    assert second.text == "Which size?"


def test_an_execution_mode_not_known_is_the_entrys_problem(rig: Rig) -> None:
    reports(rig, rig.beta, paused_run(execution_mode="telepathy"))

    entry = _only(rig)

    assert entry.commands == RESUME_OR_PRUNE
    assert entry.run is not None
    assert entry.run.problem is not None
    assert "telepathy" in entry.run.problem


def test_a_prompt_only_run_is_not_listed(rig: Rig) -> None:
    reports(rig, rig.beta, paused_run(execution_mode=ExecutionMode.PROMPT_ONLY))

    assert entries_in(rig) == ()


# --- a question on record for the pause ---------------------------------------------


def test_a_question_recorded_after_the_report_is_listed_once(rig: Rig) -> None:
    reports(rig, rig.beta, paused_run())
    assert _only(rig).kind is NeedsYouKind.PAUSED_RUN

    wait_on_pm(rig, KEY, machine=rig.beta)

    assert _only(rig).kind is NeedsYouKind.QUESTION


@pytest.mark.parametrize("lookup", [None, RunLookup(kind=LookupKind.DIRECTORY_MISSING)])
def test_a_dismissed_questions_run_is_not_listed(
    rig: Rig, lookup: RunLookup | None
) -> None:
    reports(rig, rig.beta, paused_run(lookup=lookup))
    wait_on_pm(rig, KEY, machine=rig.beta)

    document = {"run_id": KEY.run_id, "paused_at": KEY.paused_at, "reason": "over"}
    result = dismiss_from_cli(rig.store, document, rig.now)

    assert result.outcome is DismissOutcome.DISMISSED
    assert entries_in(rig) == ()


@pytest.mark.parametrize(
    ("outcome", "listed"),
    [
        (None, ()),
        (ResumeOutcome.RESUMED, ()),
        (ResumeOutcome.REFUSED, (NeedsYouKind.REFUSED_RESUME,)),
    ],
)
def test_an_answered_questions_run_is_no_paused_run(
    rig: Rig, outcome: ResumeOutcome | None, listed: tuple[NeedsYouKind, ...]
) -> None:
    reports(rig, rig.beta, paused_run())
    wait_on_pm(rig, KEY, machine=rig.beta)
    answer_it(rig, KEY, outcome)

    assert tuple(entry.kind for entry in entries_in(rig)) == listed


def test_a_question_held_for_a_request_is_not_listed(rig: Rig) -> None:
    reports(rig, rig.beta, paused_run())
    with rig.store.write() as transaction:
        insert_held_row(transaction, KEY)

    assert entries_in(rig) == ()


def test_a_later_pause_of_an_answered_run_is_listed(rig: Rig) -> None:
    earlier = QuestionKey("run-1", "2026-11-10T08:00:00+00:00")
    wait_on_pm(rig, earlier, machine=rig.beta)
    answer_it(rig, earlier, ResumeOutcome.RESUMED)
    reports(rig, rig.beta, paused_run())

    assert _only(rig).kind is NeedsYouKind.PAUSED_RUN


# --- a run no member could be found for ---------------------------------------------


def test_an_unplaced_run_is_in_the_result_with_no_member(rig: Rig) -> None:
    gone = RunLookup(kind=LookupKind.DIRECTORY_MISSING)
    reports(rig, rig.beta, paused_run(lookup=gone))

    entry = _only(rig)

    assert entry.member is None
    assert entry.commands == (prune_run_command("run-1"),)


# --- a run stopped on a BLOCKED line ------------------------------------------------


def _report_blocked(rig: Rig, gather: GatherRunsRig, tmp_path: Path) -> Path:
    """The recorded listing's ``awaits_human`` run, gathered as a machine does."""
    (forge,) = make_directories(tmp_path, "forge")
    listed = in_directory(recorded_run(BLOCKED_RUN), forge)
    document = gather.gather([listed], FakeCf({forge: CF_ID}))
    reports_text(rig, rig.beta, document.model_dump_json())
    return forge


def test_a_blocked_run_is_listed_with_the_text_of_its_line(
    rig: Rig, tmp_path: Path
) -> None:
    gather = GatherRunsRig(tmp_path)
    gather.write_run_file(BLOCKED_RUN, BLOCKED_RUN_FILE)

    forge = _report_blocked(rig, gather, tmp_path)

    entry = _only(rig)
    assert entry.text is not None
    assert "The note service API key is missing" in entry.text
    assert entry.commands[0] == resume_run_command(forge, BLOCKED_RUN)
    assert entry.run is not None
    assert entry.run.checkpoint_kind == CheckpointKind.AWAITS_HUMAN
    assert entry.run.problem is None


def test_a_blocked_run_whose_file_names_no_error_has_no_text(
    rig: Rig, tmp_path: Path
) -> None:
    gather = GatherRunsRig(tmp_path)
    gather.write_run_file(BLOCKED_RUN, BLOCKED_RUN_FILE)
    path = gather.runs_dir / f"{BLOCKED_RUN}.json"
    recorded = json.loads(path.read_text(encoding="utf-8"))
    for step in recorded["completed_steps"]:
        for action in step["action_results"]:
            action.pop("error", None)
    path.write_text(json.dumps(recorded), encoding="utf-8")

    _report_blocked(rig, gather, tmp_path)

    entry = _only(rig)
    assert entry.text is None
    assert entry.run is not None
    assert entry.run.problem is None


def test_a_blocked_run_whose_file_cannot_be_read_shows_the_problem(
    rig: Rig, tmp_path: Path
) -> None:
    _report_blocked(rig, GatherRunsRig(tmp_path), tmp_path)

    entry = _only(rig)
    assert entry.text is None
    assert entry.run is not None
    assert entry.run.problem is not None
    assert "does not exist" in entry.run.problem


# --- reports of other ages, and machines --------------------------------------------


def test_a_report_from_before_the_field_is_listed_with_no_reason(rig: Rig) -> None:
    run = paused_run(kind=CheckpointKind.LOOP_EXHAUSTED, question=None)
    stored = json.loads(RunsDocument(open_runs=(run,)).model_dump_json())
    del stored["open_runs"][0]["stopped_because"]
    reports_text(rig, rig.beta, json.dumps(stored))

    entry = _only(rig)

    assert entry.text is None
    assert entry.commands == RESUME_OR_PRUNE


def test_an_unreadable_report_hides_no_other_machines_runs(rig: Rig) -> None:
    has_checkout(rig, rig.local)
    reports(rig, rig.beta, paused_run())
    reports_text(rig, rig.local, '{"open_runs": 3}')

    assert _only(rig).machine == "beta"
    problem = machine_in(rig, "local").runs_problem
    assert problem is not None
    assert "open_runs" in problem
    assert machine_in(rig, "beta").runs_problem is None


def test_a_report_cut_at_its_limit_says_how_many_paused_runs_it_left_out(
    rig: Rig,
) -> None:
    too_long = paused_run("run-2", question="x" * RUNS_DOCUMENT_MAX_BYTES)
    cut = build_runs_document(
        paused=[paused_run(), too_long, paused_run("run-3")],
        other_open=(),
        completed=(),
        call_problems=(),
    )
    assert cut.left_out == LeftOut(paused=2)
    reports_text(rig, rig.beta, cut.model_dump_json())

    entry = _only(rig)

    assert entry.run is not None
    assert entry.run.run_id == "run-1"
    problem = machine_in(rig, "beta").runs_problem
    assert problem is not None
    assert "2 paused runs are not shown" in problem


def test_a_report_that_left_out_only_other_runs_has_no_problem(rig: Rig) -> None:
    left_out = LeftOut(open=4, completed=9)
    document = RunsDocument(open_runs=(paused_run(),), left_out=left_out)
    reports_text(rig, rig.beta, document.model_dump_json())

    assert _only(rig).machine == "beta"
    assert machine_in(rig, "beta").runs_problem is None


def test_a_removed_machines_paused_runs_leave_the_list(rig: Rig) -> None:
    reports(rig, rig.beta, paused_run())
    assert len(entries_in(rig)) == 1

    remove_the_machine(rig, "beta")

    assert entries_in(rig) == ()
