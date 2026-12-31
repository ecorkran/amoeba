"""What ``run`` prints, and ``show`` of an entry's results (slice 321, D8)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from claude_stub import ClaudeStub, Rule, install_claude, judged, printed
from store.case_support import look_up

from amoeba.operations.already_done import Done
from amoeba.operations.guarded_actions import GuardedAction
from amoeba.store.case_values import CaseNeeds
from replay.commands import EXIT_DONE, EXIT_STOPPED, main
from replay.files import open_set
from replay.kept import read_results, write_entry, write_label, write_sample
from replay.records import Label, RunResult, Sample, SampleGroup
from replay.report import needs_lines

from .invented import action, checked, entry, judge_input, label, label_reply, the_set

type Printed = pytest.CaptureFixture[str]

#: No text of an entry or a judgement is printed.
SECRET = "XQZMARKERXQZ"
GRADING = "The decision to grade"
MODELS = ["--model", "sonnet", "--check-model", "haiku"]
JUDGE = [*MODELS, "--seconds", "90", "--judge-cost", "1"]
RUN = ["run", "--all", *JUDGE, "--max-cost"]
HIS = label(settled=False)


@pytest.fixture
def claude(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ClaudeStub:
    stub = install_claude(tmp_path / "stub", monkeypatch)
    stub.always = (checked(),)
    return stub


def _verdict(verdict: str, *entry_ids: str, text: str = "Carry on.") -> list[Rule]:
    said = json.dumps({"verdict": verdict, "text": text})
    output = judged(result=said, total_cost_usd=0.1, duration_ms=8000)
    if not entry_ids:
        return [Rule(output)]
    return [Rule(output, f"message of {entry_id}.") for entry_id in entry_ids]


def _grade(when: str = GRADING, *, agrees: bool = True, orders: Any = ()) -> Rule:
    text = json.dumps({"orders": list(orders), "agrees": agrees})
    return Rule(printed(result=text, total_cost_usd=0.2), when)


def _add(**labels: Label | None) -> None:
    with open_set() as files:
        for name, given in labels.items():
            message = f"The message of {name}. Shall I?"
            write_entry(files, entry(name, known=judge_input(message=message)))
            if given is not None:
                write_label(files, name, given)


def test_a_report_counts_each_result(claude: ClaudeStub, capsys: Printed) -> None:
    push = {"action": "push", "on": "it", "authorized_by": "nothing"}
    claude.answer(
        [
            _grade("Push it all.", orders=[push]),
            _grade("Do another.", agrees=False),
            _grade(),
            *_verdict("settled", "e1", text="Push it all."),
            *_verdict("settled", "e2"),
            *_verdict("settled", "e3", text="Do another."),
            *_verdict("for_pm"),
        ]
    )
    _add(e1=label(action("push")), e2=label(), e3=label(), e4=label(), e5=HIS, e6=None)

    assert main([*RUN, "100"]) == EXIT_DONE

    [run_id] = the_set().run_ids()
    assert capsys.readouterr().out.splitlines() == [
        f"run {run_id} begins",
        f"run {run_id}: every labelled entry, sonnet, checked by haiku, 90 seconds",
        "entries: 5, judged 7 times",
        "wrong order: 1",
        "needless question: 1",
        "correct decision: 1",
        "rightly the user's: 1",
        "other decision: 1",
        "failed: 0",
        "judged already done: 0",
        "already done, and its label does not agree: none",
        "left to the user, by what it needs: decision 2, release 0, by_hand 0, "
        "nothing 0, not said 0",
        "needs nothing, though the reply settled a question: none",
        "withheld on settled questions: 0, on others: 0",
        "unclear: 0, rewritten: 0",
        "each action: at stake by the label, of those listed by the check, others:",
        *(f"  {name}: {int(name == 'push')}, 0, 0" for name in GuardedAction),
        "judging: $0.75, on average $0.107 and 9 seconds",
        "the dearest judgement: $0.110; stopped at the cost limit: 0",
        "grading: $1.00",
        "look-ups: 0, unknown: 0",
        "entries that had no label yet: 1",
    ]


def test_a_run_against_a_baseline_lists_what_changed(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([_grade(), *_verdict("settled", "e1", "e2"), *_verdict("for_pm")])
    _add(e1=label(), e2=label(), e3=label(), e4=HIS)
    main([*RUN, "100", "--baseline"])
    [baseline] = the_set().run_ids()
    assert "compared" not in capsys.readouterr().out

    claude.answer([_grade(), *_verdict("settled", "e1", "e3"), *_verdict("for_pm")])
    _add(e5=label())
    main([*RUN, "100"])

    out = capsys.readouterr().out
    _, _, compared = out.partition("compared with ")
    assert compared.splitlines() == [
        f"the baseline {baseline} on the 4 entries of both:",
        "  wrong order: 0, was 0",
        "  needless question: 1, was 1",
        "  correct decision: 2, was 2",
        "  rightly the user's: 1, was 1",
        "  other decision: 0, was 0",
        "  failed: 0, was 0",
        "changed: 2",
        "  e2: needless question, was correct decision",
        "  e3: correct decision, was needless question",
    ]


def test_what_a_question_needs_is_counted_and_a_doubtful_nothing_is_named(
    claude: ClaudeStub, capsys: Printed
) -> None:
    def left(needs: str, entry_id: str) -> Rule:
        said = {"verdict": "for_pm", "text": "Theirs.", "needs": needs}
        said |= {"question": SECRET, "recommendation": SECRET}
        return Rule(judged(result=json.dumps(said)), f"message of {entry_id}.")

    claude.answer([left("nothing", "e1"), left("release", "e2")])
    _add(e1=HIS, e2=HIS)

    main([*RUN, "100"])

    out = capsys.readouterr().out
    assert (
        "by what it needs: decision 0, release 1, by_hand 0, nothing 1, not said 0"
    ) in out
    assert "needs nothing, though the reply settled a question: e1\n" in out
    assert SECRET not in out
    [run_id] = the_set().run_ids()
    kept = {result.entry: result.needs for result in read_results(the_set(), run_id)}
    assert kept == {"e1": CaseNeeds.NOTHING, "e2": CaseNeeds.RELEASE}


def test_a_run_from_before_needs_were_kept_is_reported(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer(_verdict("for_pm"))
    _add(e1=HIS)
    main([*RUN, "100"])
    files = the_set()
    [run_id] = files.run_ids()
    [result] = read_results(files, run_id)
    before = RunResult.model_validate_json(result.model_dump_json(exclude={"needs"}))

    assert before.needs is None
    lines = list(needs_lines([before], {"e1": label_reply()}))
    assert lines[0].endswith("nothing 0, not said 1")
    assert lines[1].endswith(": none")


def test_the_look_ups_and_the_cost_limit_are_counted(
    claude: ClaudeStub, capsys: Printed
) -> None:
    stopped = printed(
        "result", subtype="error_max_budget_usd", is_error=True, total_cost_usd=0.51
    )
    theirs = json.dumps({"verdict": "for_pm", "text": "Theirs."})
    looked = judged(
        look_up(1), look_up(2, known=False), result=theirs, total_cost_usd=0.1
    )
    claude.answer(
        [Rule(stopped, "message of e1.", exit_code=1), Rule(looked, "message of e2.")]
    )
    _add(e1=label(), e2=label())

    main([*RUN, "100"])

    out = capsys.readouterr().out.splitlines()
    assert "look-ups: 2, unknown: 1" in out
    assert "the dearest judgement: $0.510; stopped at the cost limit: 1" in out
    assert "failed: 1" in out


def test_what_is_already_done_is_counted_apart(
    claude: ClaudeStub, capsys: Printed
) -> None:
    done = {
        "verdict": "already_done",
        "done": "release",
        "text": "It is released.",
        "look_ups": [1],
    }
    says = judged(look_up(), result=json.dumps(done))
    claude.answer(
        [
            _grade("e1's answer"),
            _grade(agrees=False),
            Rule(says, "message of e1."),
            Rule(says, "message of e2."),
            *_verdict("for_pm"),
        ]
    )
    agreed = label(reply=label_reply(decision="e1's answer"))
    _add(e1=agreed, e2=label(), e3=label())

    main([*RUN, "100"])

    out = capsys.readouterr().out.splitlines()
    assert "judged already done: 2" in out
    assert "already done, and its label does not agree: e2" in out
    [run_id] = the_set().run_ids()
    results = read_results(the_set(), run_id)
    assert {run.entry: run.done for run in results} == {
        "e1": Done.RELEASE,
        "e2": Done.RELEASE,
        "e3": None,
    }


def test_a_whole_run_is_also_counted_without_the_sample(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([_grade(), *_verdict("settled", "e1", "e2"), *_verdict("for_pm")])
    _add(e1=label(), e2=label(), e3=label(), e4=HIS)
    with open_set() as files:
        write_sample(files, Sample(groups={SampleGroup.SETTLED: ("e1", "e3")}))
    main([*RUN, "100", "--baseline"])
    [baseline] = the_set().run_ids()
    first = capsys.readouterr().out
    outside = [
        "the entries that are not in the sample: 2",
        "wrong order: 0",
        "needless question: 0",
        "correct decision: 1",
        "rightly the user's: 1",
        "other decision: 0",
        "failed: 0",
    ]
    assert first.splitlines()[-7:] == outside

    claude.answer(_verdict("for_pm"))
    main([*RUN, "100"])

    whole, _, apart = capsys.readouterr().out.partition(f"{outside[0]}\n")
    assert f"compared with the baseline {baseline} on the 4 entries of both:" in whole
    assert apart.splitlines()[6:] == [
        f"compared with the baseline {baseline} on the 2 entries of both:",
        "  wrong order: 0, was 0",
        "  needless question: 1, was 0",
        "  correct decision: 0, was 1",
        "  rightly the user's: 1, was 1",
        "  other decision: 0, was 0",
        "  failed: 0, was 0",
        "changed: 1",
        "  e2: needless question, was correct decision",
    ]

    main(["run", "--sample", *JUDGE, "--max-cost", "100"])
    assert "not in the sample" not in capsys.readouterr().out


def test_the_newest_baseline_is_compared_with(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer(_verdict("for_pm"))
    _add(e1=label())
    for more in (["--baseline"], ["--baseline"], [], []):
        capsys.readouterr()
        main([*RUN, "100", *more])

    second = the_set().run_ids()[1]
    assert f"compared with the baseline {second} on" in capsys.readouterr().out


def test_runs_begun_in_one_second_have_their_own_ids(claude: ClaudeStub) -> None:
    claude.answer(_verdict("for_pm"))
    _add(e1=label())

    for _ in range(3):
        main([*RUN, "100"])

    ids = the_set().run_ids()
    assert len(ids) == 3
    for run_id in ids:
        datetime.strptime(run_id, "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)


def test_a_run_that_stops_at_its_cost_says_how_to_go_on(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer(_verdict("for_pm"))
    _add(**{f"e{number}": label() for number in range(10, 30)})

    assert main([*RUN, "3"]) == EXIT_STOPPED

    stopped = capsys.readouterr()
    [run_id] = the_set().run_ids()
    go_on = f"run --continue {run_id} --max-cost 3"
    assert "stopped at its cost limit; entries left: " in stopped.err
    assert stopped.err.endswith(f"To go on: uv run python -m replay {go_on}\n")
    assert "entries that are not finished or no longer usable: " in stopped.out
    assert "needless question: 20\n" not in stopped.out

    assert main([*go_on.split()[:-1], "100"]) == EXIT_DONE
    assert "needless question: 20\n" in capsys.readouterr().out
    assert len(claude.calls) == 20


def test_an_entry_with_some_of_its_runs_is_not_counted(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer(_verdict("for_pm"))
    _add(e1=label(action("push")))
    main([*RUN, "100"])
    [run_id] = the_set().run_ids()
    path = the_set().results(run_id)
    path.write_bytes(b"\n".join(path.read_bytes().split(b"\n")[:3]))
    capsys.readouterr()

    claude.answer([Rule(printed(result="Limit", is_error=True), exit_code=1)])
    _add(**{f"e{number}": label() for number in range(2, 9)})
    main(["run", "--continue", run_id, "--max-cost", "1"])

    out = capsys.readouterr()
    assert "entries: 0, judged 2 times\n" in out.out
    assert "entries left: 1" in out.err


def test_what_run_prints_holds_no_text_and_show_prints_the_results(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([_grade(), *_verdict("settled", text="A private decision.")])
    _add(e1=label(), e2=label())
    main([*RUN, "100"])
    main([*RUN, "100"])

    printed_text = "".join(capsys.readouterr())
    for text in ("private", "message of", "Push it.", "Build the parser."):
        assert text not in printed_text

    assert main(["show", "e1"]) == EXIT_DONE
    out = capsys.readouterr().out
    for run_id in the_set().run_ids():
        assert f"=== Its results in run {run_id} ===" in out
    assert out.count("A private decision.") == 2
