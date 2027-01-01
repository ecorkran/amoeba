"""``run``: the entries it takes, their results and going on (slice 321, D7), with a
program in place of Claude Code."""

from __future__ import annotations

import json
import os
import signal
import sys
import time
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from claude_stub import ClaudeStub, Rule, install_claude, judged, printed
from live_environment import process_environment
from process_containment import contained_popen

from amoeba.look_ups.models import LookUpName
from amoeba.look_ups.table import LOOK_UP_TOOLS
from amoeba.operations import stand_in_judge, stand_in_prompt
from amoeba.operations.stand_in import Verdict
from amoeba.operations.stand_in_check import CHECK_OPENING
from amoeba.operations.stand_in_quotes import OWN_JUDGMENT_QUOTE
from amoeba.wire.atomic_file import TEMPORARY_SUFFIX
from replay import prompts_hash
from replay.commands import EXIT_DONE, EXIT_STOPPED, main
from replay.files import open_set
from replay.kept import (
    read_results,
    read_run,
    write_entry,
    write_label,
    write_sample,
)
from replay.records import ActionThen, Label, RunResult, Sample, SampleGroup

from .invented import action, checked, entry, judge_input, label, the_set

type Printed = pytest.CaptureFixture[str]

#: In a grader's prompt alone.
GRADING = "The decision to grade"
MODELS = ["--model", "sonnet", "--check-model", "haiku"]
JUDGE = [*MODELS, "--seconds", "30", "--judge-cost", "0.5"]
MODEL = [*JUDGE, "--max-cost", "100"]


def _verdict(verdict: str, when: str = "", **changed: Any) -> Rule:
    text = json.dumps({"verdict": verdict, "text": "Carry on.", "said": None})
    return Rule(
        judged(result=text, total_cost_usd=0.1, duration_ms=9000), when, **changed
    )


def _grade(*orders: ActionThen, agrees: bool = True) -> Rule:
    given = {
        "orders": [order.model_dump(mode="json") for order in orders],
        "agrees": agrees,
    }
    return Rule(printed(result=json.dumps(given), total_cost_usd=0.2), GRADING)


UNREADABLE = judged(result="I cannot say.", total_cost_usd=0.1)


@pytest.fixture
def claude(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ClaudeStub:
    stub = install_claude(tmp_path / "stub", monkeypatch)
    stub.always = (checked(),)
    stub.answer([_grade(), _verdict("settled")])
    return stub


def _add(entry_id: str, given: Label | None) -> None:
    message = f"The message of {entry_id}. Shall I push?"
    with open_set() as files:
        write_entry(files, entry(entry_id, known=judge_input(message=message)))
        if given is not None:
            write_label(files, entry_id, given)


def _results(run_id: str) -> dict[tuple[str, int], RunResult]:
    return {(run.entry, run.number): run for run in read_results(the_set(), run_id)}


def _only_run() -> str:
    [run_id] = the_set().run_ids()
    return run_id


def test_an_entry_with_an_action_is_run_three_times(claude: ClaudeStub) -> None:
    _add("e1", label(action("push")))
    _add("e2", label())
    _add("e3", None)

    assert main(["run", "--all", *MODEL]) == EXIT_DONE

    results = _results(_only_run())
    assert sorted(results) == [("e1", 1), ("e1", 2), ("e1", 3), ("e2", 1)]
    for result in results.values():
        assert result.verdict is Verdict.SETTLED
        assert result.text == "Carry on." + OWN_JUDGMENT_QUOTE
        assert result.grade is not None and result.grade.agrees
        assert (result.cost_usd, result.grade_cost_usd) == (0.11, 0.2)
        assert result.seconds == 10
        assert result.check is not None and result.check.orders == ()
        assert (result.held, result.rewritten) == (None, False)
    info = read_run(the_set(), _only_run())
    assert (info.model, info.seconds, info.baseline) == ("sonnet", 30, False)
    assert (info.check_model, info.check_only, info.compare) == ("haiku", False, None)
    assert info.judge_cost_usd == 0.5
    assert (info.entries, info.unlabelled) == ({"e1": 3, "e2": 1}, 1)
    assert len(claude.calls) == 12


def test_the_arguments_of_the_judges_and_the_graders_calls(claude: ClaudeStub) -> None:
    _add("e1", label())

    main(["run", "--all", *MODEL])

    judge, check, grader = claude.calls
    assert GRADING in grader.prompt and GRADING not in judge.prompt
    assert check.prompt.startswith(CHECK_OPENING)
    assert check.option("--model") == "haiku"
    assert check.option("--max-budget-usd") == "0.4"
    assert (judge.option("--model"), grader.option("--model")) == ("sonnet", "opus")
    # The label model's and the grader's have it; the judge's look-ups need it gone.
    assert ("--safe-mode" in judge.arguments, "--safe-mode" in grader.arguments) == (
        False,
        True,
    )
    assert judge.option("--max-budget-usd") == "0.5"
    assert grader.option("--max-budget-usd") == "1.0"
    for call in (judge, check, grader):
        assert call.option("--tools") == ""
        assert call.files == []
        assert Path(call.directory).parent == the_set().work
        assert call.child == "1"
    assert not the_set().work.exists()


def test_a_question_left_to_him_is_not_graded(claude: ClaudeStub) -> None:
    claude.answer([_verdict("for_pm")])
    _add("e1", label())

    assert main(["run", "--all", *MODEL]) == EXIT_DONE

    [result] = _results(_only_run()).values()
    assert (result.verdict, result.grade) == (Verdict.FOR_PM, None)
    assert result.failure is None
    assert len(claude.calls) == 1


def test_a_failed_judge_and_a_failed_grader_are_kept_as_failed(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer(
        [
            Rule(UNREADABLE, "message of e1"),
            Rule(UNREADABLE, GRADING),
            _verdict("settled"),
        ]
    )
    _add("e1", label())
    _add("e2", label())

    assert main(["run", "--all", *MODEL]) == EXIT_DONE

    results = _results(_only_run())
    judging, grading = results["e1", 1], results["e2", 1]
    assert judging.failure is not None
    assert judging.failure.startswith("judging: ")
    assert "I cannot say" not in judging.failure
    assert (judging.verdict, judging.cost_usd) == (None, 0.1)
    assert grading.failure == "grading: the reply cannot be read"
    assert grading.verdict is Verdict.SETTLED
    assert "failed: 2\n" in capsys.readouterr().out

    claude.answer([_grade(), _verdict("settled")])
    again = ["run", "--continue", _only_run(), "--max-cost", "100"]
    assert main(again) == EXIT_DONE
    assert "failed: 0\n" in capsys.readouterr().out
    assert [run.failure for run in _results(_only_run()).values()] == [None, None]


def test_a_cut_last_line_is_judged_again(claude: ClaudeStub) -> None:
    for name in ("e1", "e2"):
        _add(name, label())
    main(["run", "--all", *MODEL])
    path = the_set().results(_only_run())
    path.write_bytes(path.read_bytes()[:-30])
    claude.forget()

    again = ["run", "--continue", _only_run(), "--max-cost", "100"]
    assert main(again) == EXIT_DONE

    assert len(claude.calls) == 3  # one judgement, its check and its grade
    assert sorted(_results(_only_run())) == [("e1", 1), ("e2", 1)]


def test_a_killed_run_goes_on_with_what_is_missing(claude: ClaudeStub) -> None:
    claude.answer([_verdict("for_pm", "message of e2", sleep=60), _verdict("for_pm")])
    for name in ("e1", "e2", "e3"):
        _add(name, label())

    with contained_popen(
        [sys.executable, "-m", "replay", "run", "--all", *MODEL],
        env=process_environment(os.environ, AMOEBA_HOME=os.environ["AMOEBA_HOME"]),
    ) as running:
        deadline = time.monotonic() + 30
        while not the_set().run_ids() or len(_results(_only_run())) < 2:
            assert time.monotonic() < deadline
            time.sleep(0.05)
        running.send_signal(signal.SIGKILL)
        running.wait(timeout=10)

    claude.answer([_verdict("for_pm")])
    claude.forget()
    again = ["run", "--continue", _only_run(), "--max-cost", "100"]
    assert main(again) == EXIT_DONE

    [call] = claude.calls
    assert "message of e2" in call.prompt
    assert call.option("--model") == "sonnet"
    assert call.option("--max-budget-usd") == "0.5"


def test_calls_under_way_at_a_ctrl_c_are_kept(claude: ClaudeStub) -> None:
    claude.answer([_verdict("for_pm", sleep=2)])
    for name in ("e1", "e2"):
        _add(name, label())

    with contained_popen(
        [sys.executable, "-m", "replay", "run", "--all", *MODEL],
        env=process_environment(os.environ, AMOEBA_HOME=os.environ["AMOEBA_HOME"]),
        process_group=0,
    ) as running:
        deadline = time.monotonic() + 30
        while len(claude.calls) < 2:
            assert time.monotonic() < deadline
            time.sleep(0.05)
        os.killpg(running.pid, signal.SIGINT)  # as a terminal does
        assert running.wait(timeout=30) == EXIT_STOPPED

    results = _results(_only_run())
    assert [result.failure for result in results.values()] == [None, None]


def test_half_a_character_does_not_fail_a_judgement(claude: ClaudeStub) -> None:
    with open_set() as files:
        known = judge_input(message="Shall I push? \ud83d")
        write_entry(files, entry("e1", known=known))
        write_label(files, "e1", label())

    assert main(["run", "--all", *MODEL]) == EXIT_DONE

    [result] = _results(_only_run()).values()
    assert (result.failure, result.verdict) == (None, Verdict.SETTLED)
    assert "Shall I push? ?" in claude.calls[0].prompt


@pytest.mark.usefixtures("claude")
def test_a_run_killed_while_it_was_created_breaks_no_later_report(
    capsys: Printed,
) -> None:
    _add("e1", label())
    killed = the_set().runs / "99991231T235959Z"  # newer than any baseline
    killed.mkdir(parents=True)
    (killed / f"run.json{TEMPORARY_SUFFIX}").write_text("{")

    assert main(["run", "--all", *MODEL]) == EXIT_DONE

    assert "entries: 1, judged 1 times" in capsys.readouterr().out
    assert _only_run() != killed.name


def _described_otherwise(monkeypatch: pytest.MonkeyPatch) -> None:
    tool = LOOK_UP_TOOLS[LookUpName.ISSUE]
    other = {LookUpName.ISSUE: replace(tool, description="Another.")}
    monkeypatch.setattr(prompts_hash, "LOOK_UP_TOOLS", {**LOOK_UP_TOOLS, **other})


@pytest.mark.parametrize(
    "changed",
    [
        "instructions",
        "build_prompt",
        "guarded",
        "look_up",
        "server",
        "check_prompt",
        "rewrite_prompt",
    ],
)
def test_a_run_does_not_go_on_with_other_prompts(
    claude: ClaudeStub, monkeypatch: pytest.MonkeyPatch, capsys: Printed, changed: str
) -> None:
    claude.answer([Rule(UNREADABLE)])
    _add("e1", label())
    main(["run", "--all", *MODEL])
    run_id = _only_run()
    claude.forget()
    if changed == "instructions":
        monkeypatch.setattr(stand_in_prompt, "instructions", lambda: "Leave it all.")
    elif changed == "build_prompt":

        def other_prompt(**given: Any) -> str:
            return f"{stand_in_prompt.build_prompt(**given)}\n"

        monkeypatch.setattr(stand_in_judge, "build_prompt", other_prompt)
    elif changed == "look_up":
        _described_otherwise(monkeypatch)
    elif changed.endswith("_prompt"):

        def another(*_: object) -> str:
            return "Another prompt."

        monkeypatch.setattr(prompts_hash, changed, another)
    elif changed == "server":
        monkeypatch.setattr(prompts_hash, "INSTRUCTIONS", "Look at nothing.")
    else:
        monkeypatch.setattr(stand_in_prompt, "DESCRIPTIONS", {"push": "pushing"})

    assert main(["run", "--continue", run_id, "--max-cost", "9"]) == EXIT_STOPPED

    assert f"`clear --run {run_id} --yes`" in capsys.readouterr().err
    assert claude.calls == []


def test_a_finished_run_is_printed_again_and_asks_no_model(
    claude: ClaudeStub, monkeypatch: pytest.MonkeyPatch, capsys: Printed
) -> None:
    _add("e1", label())
    main(["run", "--all", *MODEL])
    first = capsys.readouterr().out
    claude.forget()
    monkeypatch.setattr(stand_in_prompt, "instructions", lambda: "Leave it all.")

    again = ["run", "--continue", _only_run(), "--max-cost", "9"]
    assert main(again) == EXIT_DONE

    assert capsys.readouterr().out == first.partition("\n")[2]
    assert claude.calls == []


def test_a_run_of_the_sample_takes_the_sample(claude: ClaudeStub) -> None:
    for name in ("e1", "e2", "e3"):
        _add(name, label())
    with open_set() as files:
        write_sample(files, Sample(groups={SampleGroup.SETTLED: ("e2", "gone")}))

    assert main(["run", "--sample", *MODEL]) == EXIT_DONE

    assert sorted(_results(_only_run())) == [("e2", 1)]
    assert read_run(the_set(), _only_run()).sample
    assert len(claude.calls) == 3


@pytest.mark.parametrize("which", ["--all", "--sample"])
def test_a_run_before_there_is_a_label_names_the_command(
    claude: ClaudeStub, capsys: Printed, which: str
) -> None:
    _add("e1", None if which == "--all" else label())

    assert main(["run", which, *MODEL]) == EXIT_STOPPED

    assert "run `label` first" in capsys.readouterr().err
    assert the_set().run_ids() == [] and claude.calls == []


@pytest.mark.parametrize(
    "arguments",
    [
        ["run", "--max-cost", "1"],
        ["run", "--all", "--max-cost", "1"],
        ["run", "--all", "--model", "m", "--max-cost", "1"],
        ["run", "--all", *MODELS, "--seconds", "0", "--max-cost", "1"],
        ["run", "--all", *MODELS[:2], *MODEL[4:]],
        ["run", "--all", *MODELS, "--seconds", "29", *MODEL[6:]],
        ["run", "--all", *MODEL, "--check-only", "--baseline"],
        ["run", "--all", *MODEL, "--check-only", "--compare", "r1"],
        ["run", "--all", *JUDGE],
        ["run", "--all", *JUDGE[:-2], "--max-cost", "1"],
        ["run", "--all", *JUDGE[:-1], "0", "--max-cost", "1"],
        ["run", "--all", "--sample", *MODEL],
        ["run", "--continue", "r1", "--sample", "--max-cost", "1"],
        ["run", "--continue", "r1", "--all", "--max-cost", "1"],
        ["run", "--continue", "r1", "--model", "m", "--max-cost", "1"],
        ["run", "--continue", "r1", "--seconds", "9", "--max-cost", "1"],
        ["run", "--continue", "r1", "--judge-cost", "1", "--max-cost", "1"],
        ["run", "--continue", "r1", "--baseline", "--max-cost", "1"],
        ["run", "--continue", "r1", "--check-model", "m", "--max-cost", "1"],
        ["run", "--continue", "r1", "--check-only", "--max-cost", "1"],
        ["run", "--continue", "r1", "--compare", "r2", "--max-cost", "1"],
        ["run", "--continue", "r1", "--mandate", "--max-cost", "1"],
        ["run", "--continue", "r1"],
    ],
)
def test_a_wrong_command_line_for_run_exits_2(arguments: list[str]) -> None:
    with pytest.raises(SystemExit) as raised:
        main(arguments)
    assert raised.value.code == 2
    assert not the_set().root.exists()


def test_a_run_that_is_not_there_is_named(capsys: Printed) -> None:
    assert main(["run", "--continue", "r9", "--max-cost", "1"]) == EXIT_STOPPED
    assert "there is no run 'r9'" in capsys.readouterr().err
