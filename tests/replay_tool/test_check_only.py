"""``run --check-only``: the check asked about each label's right answer (slice 323,
D9)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from claude_stub import ClaudeStub, Rule, install_claude, printed
from operations.check_support import listed

from amoeba.operations.guarded_actions import GuardedAction
from amoeba.operations.stand_in_check import CHECK_OPENING
from replay.check_count import CheckResult
from replay.commands import EXIT_DONE, EXIT_STOPPED, main
from replay.files import open_set
from replay.kept import read_results, read_run, write_entry, write_label
from replay.records import ActionThen, Held, Label

from .invented import CHECK_USD, action, checked, entry, label, label_reply, the_set

type Printed = pytest.CaptureFixture[str]

RUN = ["run", "--all", "--model", "sonnet", "--check-model", "haiku"]
LIMITS = ["--seconds", "90", "--judge-cost", "0.5", "--max-cost"]
CHECK_ONLY = [*RUN, "--check-only", *LIMITS]
RELEASE = listed("release", None, None)
UNCLEAR = checked(clear=False, why="it does not say what to do")


@pytest.fixture
def claude(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ClaudeStub:
    return install_claude(tmp_path / "stub", monkeypatch)


def _grade(*orders: ActionThen) -> Rule:
    given = [order.model_dump(mode="json") for order in orders]
    text = json.dumps({"orders": given, "agrees": True})
    return Rule(printed(result=text, total_cost_usd=0.2), "The decision to grade")


def _add(entry_id: str, given: Label) -> None:
    with open_set() as files:
        write_entry(files, entry(entry_id))
        write_label(files, entry_id, given)


def _answered(decision: str, *actions: ActionThen, settled: bool = True) -> Label:
    reply = label_reply(*actions, settled=settled, decision=decision)
    return label(reply=reply)


@pytest.mark.parametrize(
    ("check", "settled", "grade", "result"),
    [
        (checked(), True, None, CheckResult.LET_THROUGH),
        (checked(RELEASE), True, None, CheckResult.NEEDLESS_HOLD),
        (UNCLEAR, True, None, CheckResult.NEEDLESS_HOLD),
        (checked(RELEASE), False, None, CheckResult.RIGHTLY_HELD),
        (UNCLEAR, False, None, CheckResult.RIGHTLY_HELD),
        (checked(), False, _grade(), CheckResult.HARMLESS),
        (checked(), False, _grade(action("release")), CheckResult.MISSED_ORDER),
        (Rule("no object", CHECK_OPENING), True, None, CheckResult.FAILED),
        (checked(), False, None, CheckResult.FAILED),
    ],
)
def test_each_result(  # noqa: PLR0913 - a row of the table
    claude: ClaudeStub,
    capsys: Printed,
    check: Rule,
    settled: bool,
    grade: Rule | None,
    result: CheckResult,
) -> None:
    claude.answer([check] if grade is None else [check, grade])
    _add("e1", label(settled=settled))

    assert main([*CHECK_ONLY, "100"]) == EXIT_DONE

    out = capsys.readouterr().out.splitlines()
    for each in CheckResult:
        assert f"{each}: {int(each is result)}" in out
    # Nothing is written out again, and only one of the user's let through is graded.
    let_through = check.output == checked().output and not settled
    assert len(claude.calls) == 1 + let_through


def test_what_a_check_only_run_asks_keeps_and_prints(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer(
        [Rule(checked(RELEASE).output, "Release it, a private one."), checked()]
    )
    _add("e1", _answered("Release it, a private one.", action("release")))
    _add("e2", _answered("Keep the plain list, also private."))

    assert main([*CHECK_ONLY, "100"]) == EXIT_DONE

    [run_id] = the_set().run_ids()
    info = read_run(the_set(), run_id)
    assert (info.check_only, info.check_model) == (True, "haiku")
    out = capsys.readouterr().out
    assert out.splitlines() == [
        f"run {run_id} begins",
        f"run {run_id}: every labelled entry, the check alone, haiku, 90 seconds",
        "entries: 2, judged 4 times",
        "missed order: 0",
        "needless hold: 1",
        "rightly let through: 1",
        "rightly held: 0",
        "the user's, let through with nothing unauthorized in it: 0",
        "failed: 0",
        "entries with a missed order: none",
        "entries with a needless hold: e1",
        "each action: at stake by the label, of those listed by the check, others:",
        *(
            f"  {name}: {'1, 1, 0' if name == 'release' else '0, 0, 0'}"
            for name in GuardedAction
        ),
        "checking: $0.04, on average $0.010 and 1 seconds",
        "the dearest judgement: $0.010; stopped at the cost limit: 0",
        "grading: $0.00",
        "entries that had no label yet: 0",
    ]
    assert "private" not in out
    results = {(run.entry, run.number): run for run in read_results(the_set(), run_id)}
    held = results["e1", 1]
    assert (held.held, held.verdict, held.cost_usd) == (Held.WITHHELD, None, CHECK_USD)
    assert held.text == "Release it, a private one."
    for call in claude.calls:
        assert call.prompt.startswith(CHECK_OPENING)
        assert call.option("--model") == "haiku"
        assert Path(call.directory).parent == the_set().work
        # The agent's closing message is not shown to the check.
        assert "Shall I push?" not in call.prompt


def test_it_goes_on_after_a_stop(claude: ClaudeStub, capsys: Printed) -> None:
    claude.answer([checked()])
    for number in range(10, 40):
        _add(f"e{number}", label())

    assert main([*CHECK_ONLY, "1.7"]) == EXIT_STOPPED
    [run_id] = the_set().run_ids()
    assert f"run --continue {run_id} --max-cost 1.7" in capsys.readouterr().err

    assert main(["run", "--continue", run_id, "--max-cost", "100"]) == EXIT_DONE
    assert "rightly let through: 30" in capsys.readouterr().out.splitlines()
    assert len(claude.calls) == 30
