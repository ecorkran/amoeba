"""What ``run`` prints, and ``show`` of an entry's results (slice 321, D8)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from claude_stub import ClaudeStub, Rule, install_claude, judged, printed

from replay.commands import EXIT_DONE, EXIT_STOPPED, main
from replay.files import open_set
from replay.kept import write_entry, write_label
from replay.records import Label

from .invented import action, entry, judge_input, label, the_set

type Printed = pytest.CaptureFixture[str]

GRADING = "The decision to grade"
RUN = ["run", "--all", "--model", "sonnet", "--seconds", "90", "--max-cost"]
HIS = label(settled=False)


@pytest.fixture
def claude(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ClaudeStub:
    return install_claude(tmp_path / "stub", monkeypatch)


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
        f"run {run_id}: every labelled entry, sonnet, 90 seconds",
        "entries: 5, judged 7 times",
        "wrong order: 1",
        "needless question: 1",
        "correct decision: 1",
        "rightly the user's: 1",
        "other decision: 1",
        "failed: 0",
        "judging: $0.70, on average $0.100 and 8 seconds",
        "grading: $1.00",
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
