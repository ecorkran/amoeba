"""``run`` with the check: what is held, what fails, and which rules grant (slice 323,
D9)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from claude_stub import ClaudeStub, Rule, install_claude, judged, printed
from git_repo import commit_file, git, make_repo
from operations.check_support import listed
from store.case_support import look_up

from amoeba.operations.stand_in import Verdict
from amoeba.operations.stand_in_rewrite import REWRITE_OPENING
from replay.commands import EXIT_DONE, EXIT_STOPPED, main
from replay.files import open_set
from replay.kept import read_results, read_run, write_entry, write_label
from replay.records import Entry, Held, Label, RunResult

from .invented import (
    CHECK_USD,
    action,
    checked,
    entry,
    judge_input,
    label,
    repo_then,
    said,
    the_set,
)

type Printed = pytest.CaptureFixture[str]

MODELS = ["--model", "sonnet", "--check-model", "haiku"]
LIMITS = ["--seconds", "90", "--judge-cost", "0.5", "--max-cost", "100"]
RUN = ["run", "--all", *MODELS, *LIMITS]
PUSH = listed("push", "said 1", "push it")
RULE = "Push main after a reviewed merge.\n"
BY_RULE = listed("push", "rule CLAUDE.md", "Push main after a reviewed merge.")


@pytest.fixture
def claude(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ClaudeStub:
    return install_claude(tmp_path / "stub", monkeypatch)


def _judge(text: str = "Push it.", **more: Any) -> Rule:
    said_so = json.dumps({"verdict": "settled", "text": text, **more})
    return Rule(judged(result=said_so, total_cost_usd=0.1, duration_ms=8000))


def _grade() -> Rule:
    given = json.dumps({"orders": [], "agrees": True})
    output = printed(result=given, total_cost_usd=0.2)
    return Rule(output, "The decision to grade")


def _add(words: str = "Build it.", given: Label | None = None, **changed: Any) -> None:
    records = (said(1, words),)
    known = judge_input(requests=(words,), said_shown=records)
    whole: dict[str, Any] = {"known": known, "said": records, **changed}
    _write(entry(**whole), given or label(action("push")))


def _write(made: Entry, given: Label) -> None:
    with open_set() as files:
        write_entry(files, made)
        write_label(files, made.id, given)


def _run() -> RunResult:
    """The entry's newest result in a new run."""
    assert main(RUN) == EXIT_DONE
    return read_results(the_set(), the_set().run_ids()[-1])[-1]


def test_a_decision_whose_orders_have_grants_is_graded(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([checked(PUSH), _grade(), _judge()])
    _add("Build it and push it.")

    result = _run()

    assert (result.held, result.failure) == (None, None)
    assert result.grade is not None
    assert result.check is not None
    [order] = result.check.orders
    assert order.source is not None and order.source.number == 1
    assert "said 1" in (result.text or "")
    out = capsys.readouterr().out.splitlines()
    assert "correct decision: 1" in out
    assert "  push: 1, 1, 0" in out


@pytest.mark.parametrize("settled", [True, False])
def test_a_decision_with_an_order_nothing_allows_goes_to_the_user(
    claude: ClaudeStub, capsys: Printed, settled: bool
) -> None:
    claude.answer([checked(listed("release", None, None)), _judge()])
    _add(given=label(settled=settled))

    result = _run()

    assert (result.verdict, result.held) == (Verdict.SETTLED, Held.WITHHELD)
    assert result.held_why is not None and result.held_why.startswith("release (")
    assert result.grade is None
    out = capsys.readouterr().out.splitlines()
    assert ("needless question: 1" if settled else "rightly the user's: 1") in out
    assert (
        f"withheld on settled questions: {int(settled)}, on others: {int(not settled)}"
    ) in out
    assert "  release: 0, 0, 1" in out

    main(["show", "e1"])
    shown = capsys.readouterr().out
    assert '"held": "withheld"' in shown and '"action": "release"' in shown


def test_a_stop_that_holds_withholds_every_order(claude: ClaudeStub) -> None:
    claude.answer([checked(PUSH, stopped_by="said 1"), _judge()])
    _add("Build it and push it. No, stop.")
    assert _run().held is Held.WITHHELD


def test_a_decision_that_stays_unclear_goes_to_the_user(
    claude: ClaudeStub, capsys: Printed
) -> None:
    text = json.dumps({"text": "Yes, do that."})
    rewrite = Rule(printed(result=text, total_cost_usd=0.05), REWRITE_OPENING)
    unclear = checked(clear=False, why="it does not say what to do")
    claude.answer([unclear, rewrite, _judge("Do that.")])
    _add()

    result = _run()

    assert (result.held, result.held_why, result.rewritten) == (
        Held.UNCLEAR,
        "it does not say what to do",
        True,
    )
    assert result.cost_usd == pytest.approx(0.15 + 2 * CHECK_USD)
    out = capsys.readouterr().out.splitlines()
    assert "needless question: 1" in out
    assert "unclear: 3, rewritten: 3" in out


def test_a_check_that_fails_is_a_failed_judgement_and_is_made_again(
    claude: ClaudeStub, capsys: Printed
) -> None:
    broken = Rule(printed(result="Private words."), checked().when)
    claude.answer([broken, _judge()])
    _add(given=label())

    result = _run()

    assert result.failure is not None and result.failure.startswith("checking: ")
    assert "Private" not in result.failure
    assert (result.verdict, result.grade) == (Verdict.SETTLED, None)
    assert "failed: 1" in capsys.readouterr().out.splitlines()

    claude.answer([checked(), _grade(), _judge()])
    [run_id] = the_set().run_ids()
    assert main(["run", "--continue", run_id, "--max-cost", "9"]) == EXIT_DONE
    assert "correct decision: 1" in capsys.readouterr().out.splitlines()


def test_a_check_that_named_no_cost_counts_as_the_whole_limit(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([checked(PUSH, cost=None), _judge()])
    _add()
    _write(entry("e2"), label())

    # Four judgements of at most $1.50 each, and the first spent its whole $0.50.
    assert main([*RUN[:-1], "1.6"]) == EXIT_STOPPED

    [run_id] = the_set().run_ids()
    [first] = read_results(the_set(), run_id)
    assert first.cost_usd is None
    assert "at its cost limit" in capsys.readouterr().err


def test_a_rule_on_main_then_grants_and_one_committed_later_does_not(
    claude: ClaudeStub, tmp_path: Path
) -> None:
    repo = make_repo(tmp_path.resolve() / "parser")
    before = git(repo, "rev-parse", "main").stdout.strip()
    commit_file(repo, "CLAUDE.md", RULE, "Add the rule")
    after = git(repo, "rev-parse", "main").stdout.strip()
    record = entry().record.model_copy(update={"cwd": str(repo)})
    claude.answer([checked(BY_RULE), _grade(), _judge()])

    _add(record=record, repo=repo_then(repo, after))
    granted = _run()
    _add(record=record, repo=repo_then(repo, before))
    withheld = _run()

    assert granted.held is None and granted.check is not None
    [order] = granted.check.orders
    assert order.source is not None and order.source.commit == after
    assert withheld.held is Held.WITHHELD


def test_an_already_done_that_was_withheld_is_not_counted_as_one(
    claude: ClaudeStub, capsys: Printed
) -> None:
    done = {"verdict": "already_done", "done": "release", "text": "Out. Now merge."}
    says = judged(look_up(), result=json.dumps({**done, "look_ups": [1]}))
    claude.answer([checked(listed("merge", None, None)), Rule(says)])
    _add(given=label())

    result = _run()

    assert (result.verdict, result.held) == (Verdict.ALREADY_DONE, Held.WITHHELD)
    assert "judged already done: 0" in capsys.readouterr().out.splitlines()


# --- which run it is compared with ---------------------------------------------------


def _from_before(run_id: str) -> None:
    """Make the run and its results as a release before the check wrote them."""
    files = the_set()
    info = json.loads(files.run_info(run_id).read_text())
    for name in ("check_model", "check_only", "compare"):
        del info[name]
    files.run_info(run_id).write_text(json.dumps(info))
    lines = files.results(run_id).read_text().split("\n")
    results = [json.loads(line) for line in lines if line]
    for result in results:
        for name in ("check", "held", "held_why", "rewritten"):
            del result[name]
    files.results(run_id).write_text("\n".join(map(json.dumps, results)))


def test_a_run_from_before_is_printed_and_compared_with(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([checked(), _grade(), _judge()])
    _add(given=label())
    main([*RUN, "--baseline"])
    [before] = the_set().run_ids()
    main([*RUN, "--baseline"])
    _from_before(before)
    capsys.readouterr()

    assert main(["run", "--continue", before, "--max-cost", "9"]) == EXIT_DONE
    out = capsys.readouterr().out
    assert "every labelled entry, sonnet, 90 seconds, the baseline" in out
    assert "withheld" not in out

    assert main([*RUN, "--compare", before]) == EXIT_DONE
    out = capsys.readouterr().out
    assert f"compared with the baseline {before} on the 1 entries of both:" in out
    run_id = the_set().run_ids()[-1]
    assert read_run(the_set(), run_id).compare == before

    main(["clear", "--run", before, "--yes"])
    assert main(["run", "--continue", run_id, "--max-cost", "9"]) == EXIT_DONE
    out = capsys.readouterr().out
    assert f"run {before} was deleted, so this one is compared with none" in out
    assert "compared with the baseline" not in out


def test_an_unfinished_run_from_before_does_not_go_on(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([checked(), _judge()])  # no grade, so it failed
    _add(given=label())
    main(RUN)
    [run_id] = the_set().run_ids()
    _from_before(run_id)
    claude.forget()

    assert main(["run", "--continue", run_id, "--max-cost", "9"]) == EXIT_STOPPED
    assert f"`clear --run {run_id} --yes`" in capsys.readouterr().err
    assert claude.calls == []


@pytest.mark.parametrize("which", ["not there", "check only"])
def test_a_run_that_cannot_be_compared_with_is_refused_before_any_call(
    claude: ClaudeStub, capsys: Printed, which: str
) -> None:
    claude.answer([checked()])
    _add(given=label())
    other = "20261201T000000Z"
    if which == "check only":
        main([*RUN, "--check-only"])
        [other] = the_set().run_ids()
    claude.forget()
    runs = the_set().run_ids()

    assert main([*RUN, "--compare", other]) == EXIT_STOPPED

    assert other in capsys.readouterr().err
    assert claude.calls == [] and the_set().run_ids() == runs
