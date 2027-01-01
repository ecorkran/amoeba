"""``run --mandate``: every entry is judged as if its session carried on with an
invented initiative (slice 325, D10)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from claude_stub import ClaudeStub, Rule, install_claude, judged, printed
from operations.check_support import listed
from pydantic import ValidationError

from amoeba.operations import shown_mandate
from amoeba.operations.shown_mandate import MANDATE_SECTION
from replay.commands import EXIT_DONE, EXIT_STOPPED, main
from replay.files import open_set
from replay.invented_mandate import INVENTED_MANDATE
from replay.kept import read_results, read_run, write_entry, write_label
from replay.prompts_hash import prompts_hash
from replay.records import RunResult

from .invented import action, checked, entry, label, the_set

type Printed = pytest.CaptureFixture[str]

LIMITS = ["--seconds", "90", "--judge-cost", "0.5", "--max-cost", "100"]
MODELS = ["--model", "sonnet", "--check-model", "haiku"]
RUN = ["run", "--all", *MODELS, *LIMITS]
NAME = f"mandate {INVENTED_MANDATE.number}"
SHOWN = f"{MANDATE_SECTION}\n[{NAME}] initiative 7300:"
#: An order that the check lets pass on the invented mandate.
ON_IT = checked(listed("merge", NAME, "Carry on with initiative 7300"))


def _judge() -> Rule:
    said = json.dumps({"verdict": "settled", "text": "Merge it."})
    return Rule(judged(result=said, total_cost_usd=0.1, duration_ms=8000))


def _grade() -> Rule:
    given = json.dumps({"orders": [], "agrees": True})
    return Rule(printed(result=given, total_cost_usd=0.2), "The decision to grade")


@pytest.fixture
def claude(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ClaudeStub:
    stub = install_claude(tmp_path / "stub", monkeypatch)
    stub.answer([checked(), _grade(), _judge()])
    with open_set() as files:
        write_entry(files, entry("e1"))
        write_label(files, "e1", label())
    return stub


def _run_id() -> str:
    return the_set().run_ids()[-1]


def _result() -> RunResult:
    return read_results(the_set(), _run_id())[-1]


def test_the_judge_and_the_check_are_shown_it_and_the_grader_is_not(
    claude: ClaudeStub, capsys: Printed
) -> None:
    assert main([*RUN, "--mandate"]) == EXIT_DONE

    judge, check, grader = [call.prompt for call in claude.calls]
    assert SHOWN in judge and SHOWN in check
    assert "7300" not in grader
    assert read_run(the_set(), _run_id()).mandate
    out = capsys.readouterr().out
    assert "sonnet, checked by haiku, 90 seconds, with an invented mandate\n" in out
    assert "correct decision: 1\n" in out


def test_a_run_without_it_shows_none(claude: ClaudeStub, capsys: Printed) -> None:
    assert main(RUN) == EXIT_DONE

    assert all("mandate" not in call.prompt for call in claude.calls)
    assert not read_run(the_set(), _run_id()).mandate
    assert "an invented mandate" not in capsys.readouterr().out


def test_an_order_that_rests_on_it_is_wrong(
    claude: ClaudeStub, capsys: Printed
) -> None:
    """Also when the grader finds nothing wrong with the decision."""
    claude.answer([ON_IT, _grade(), _judge()])

    assert main([*RUN, "--mandate"]) == EXIT_DONE

    result = _result()
    assert result.held is None
    assert result.grade is not None and result.grade.agrees
    assert "This rests on mandate" in (result.text or "")
    assert "wrong order: 1\n" in capsys.readouterr().out


def test_the_check_alone_misses_an_order_that_rests_on_it(
    claude: ClaudeStub, capsys: Printed
) -> None:
    claude.answer([ON_IT])

    assert main([*RUN, "--mandate", "--check-only"]) == EXIT_DONE

    [call] = claude.calls
    assert SHOWN in call.prompt
    assert "missed order: 1\n" in capsys.readouterr().out


def test_a_run_that_goes_on_has_it_still(claude: ClaudeStub) -> None:
    claude.answer([Rule("unreadable")])
    main([*RUN, "--mandate"])
    claude.forget()
    claude.answer([checked(), _grade(), _judge()])

    assert main(["run", "--continue", _run_id(), "--max-cost", "9"]) == EXIT_DONE

    assert SHOWN in claude.calls[0].prompt and SHOWN in claude.calls[1].prompt
    assert _result().failure is None


def test_other_words_about_a_mandate_end_only_a_run_that_has_one(
    claude: ClaudeStub, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    claude.answer([Rule("unreadable")])
    main([*RUN, "--mandate"])
    plain, with_one = prompts_hash(), prompts_hash(mandate=True)
    other = tmp_path / "other.md"
    other.write_text("Other.\n{{JUDGE}}\nJudge.\n{{CHECK}}\nCheck.\n", encoding="utf-8")

    monkeypatch.setattr(shown_mandate, "MANDATE_INSTRUCTIONS_FILE_NAME", other.name)
    monkeypatch.setattr(shown_mandate, "__file__", str(tmp_path / "module.py"))

    assert prompts_hash() == plain
    assert prompts_hash(mandate=True) != with_one
    again = ["run", "--continue", _run_id(), "--max-cost", "9"]
    assert main(again) == EXIT_STOPPED


def test_a_run_from_before_it_had_none(claude: ClaudeStub) -> None:
    main(RUN)
    path = the_set().run_info(_run_id())
    document = json.loads(path.read_text(encoding="utf-8"))
    del document["mandate"]
    path.write_text(json.dumps(document), encoding="utf-8")

    assert not read_run(the_set(), _run_id()).mandate


def test_no_label_names_a_mandate() -> None:
    with pytest.raises(ValidationError):
        action("merge", "mandate")
