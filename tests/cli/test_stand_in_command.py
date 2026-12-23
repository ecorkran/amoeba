"""``amoeba stand-in``: the Stop hook's input, decision and failure paths."""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any

import pytest
from broken_homes import BROKEN_HOMES
from transcript_entries import (
    PEER_MESSAGE,
    SLASH_COMMAND_INSTRUCTIONS,
    SUMMARY_RESTORE,
    TEXT,
    TOOL_USE,
    pm_prompt,
    stand_in_feedback,
    transcript_lines,
)

from amoeba.cli import stand_in_command
from amoeba.cli.stand_in_command import (
    StandInError,
    closing_message,
    run_stand_in,
)
from amoeba.operations.stand_in import CHILD_ENV_VAR, Judgement, Verdict, reason_for

SESSION = "3f2a9c1e-0000-4000-8000-000000000001"
HANDOFF = "Want me to run the task review too?"
#: The closing message of issue 46: a restored summary, with its next step.
RESTORED = "Restored. The next step is the task breakdown for slice 432. Go ahead?"


def _no_standing(_cwd: Path) -> str:
    """``gather_standing`` for a test that is not about the standing answers."""
    return ""


def _session(tmp_path: Path, *entries: dict[str, Any]) -> dict[str, Any]:
    """The hook's input for a session whose transcript holds ``entries``."""
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("\n".join(transcript_lines(*entries)), encoding="utf-8")
    return {
        "session_id": SESSION,
        "cwd": str(tmp_path),
        "transcript_path": str(transcript),
    }


def _asked(tmp_path: Path) -> dict[str, Any]:
    """The hook's input for a session where the PM asked for work."""
    return _session(tmp_path, pm_prompt("Implement the slice.", "p1"), TEXT)


def _run(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    hook_input: dict[str, Any],
) -> tuple[int, str, str]:
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(hook_input)))
    code = run_stand_in()
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def _stub_model(monkeypatch: pytest.MonkeyPatch, judgement: Judgement) -> list[str]:
    prompts: list[str] = []

    def fake(prompt: str) -> Judgement:
        prompts.append(prompt)
        return judgement

    monkeypatch.setattr(stand_in_command, "ask_model", fake)
    monkeypatch.setattr(stand_in_command, "gather_standing", _no_standing)
    return prompts


def test_a_settled_handoff_blocks_the_stop_with_the_instruction(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    _stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it."))
    code, out, _ = _run(
        monkeypatch,
        capsys,
        {**_asked(tmp_path), "last_assistant_message": HANDOFF},
    )
    assert code == 0
    assert json.loads(out) == {"decision": "block", "reason": reason_for("Run it.")}


def test_a_question_for_the_pm_lets_the_turn_end(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    _stub_model(monkeypatch, Judgement(Verdict.FOR_PM, "It spends money."))
    code, out, _ = _run(
        monkeypatch,
        capsys,
        {**_asked(tmp_path), "last_assistant_message": HANDOFF},
    )
    assert (code, out) == (0, "")


def test_no_handoff_and_an_uncounted_second_stop_make_no_model_call(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    prompts = _stub_model(monkeypatch, Judgement(Verdict.SETTLED, "x"))
    asked = _asked(tmp_path)
    _run(monkeypatch, capsys, {**asked, "last_assistant_message": "Done."})
    _run(
        monkeypatch,
        capsys,
        {**asked, "last_assistant_message": HANDOFF, "stop_hook_active": True},
    )
    assert prompts == []


def test_a_second_handoff_after_more_work_is_judged_with_the_first_decision_shown(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    prompts = _stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Fix both."))
    session = _session(
        tmp_path,
        pm_prompt("Design slice 432.", "p1"),
        TEXT,
        stand_in_feedback("Run the review."),
        TOOL_USE,
        TEXT,
    )
    hook_input = {
        **session,
        "last_assistant_message": "Two findings. Want me to fix them?",
        "stop_hook_active": True,
    }
    _, out, _ = _run(monkeypatch, capsys, hook_input)

    assert json.loads(out)["reason"] == reason_for("Fix both.")
    [prompt] = prompts
    assert (
        "earlier decisions in this turn, oldest first ===\n- Run the review." in prompt
    )


def test_an_agent_that_declined_the_decision_is_not_judged_again(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    prompts = _stub_model(monkeypatch, Judgement(Verdict.SETTLED, "x"))
    session = _session(
        tmp_path,
        pm_prompt("Design slice 432.", "p1"),
        TOOL_USE,
        stand_in_feedback("Run the review."),
        TEXT,
    )
    hook_input = {
        **session,
        "last_assistant_message": HANDOFF,
        "stop_hook_active": True,
    }
    assert _run(monkeypatch, capsys, hook_input)[:2] == (0, "")
    assert prompts == []


def test_the_judges_own_session_is_never_judged(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    prompts = _stub_model(monkeypatch, Judgement(Verdict.SETTLED, "x"))
    monkeypatch.setenv(CHILD_ENV_VAR, "1")
    code, out, _ = _run(
        monkeypatch,
        capsys,
        {**_asked(tmp_path), "last_assistant_message": HANDOFF},
    )
    assert (code, out, prompts) == (0, "", [])


def test_a_failed_model_call_is_one_stderr_line_and_exit_1(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    def fail(prompt: str) -> Judgement:
        raise StandInError("the model call timed out")

    monkeypatch.setattr(stand_in_command, "ask_model", fail)
    monkeypatch.setattr(stand_in_command, "gather_standing", _no_standing)
    code, out, err = _run(
        monkeypatch,
        capsys,
        {**_asked(tmp_path), "last_assistant_message": HANDOFF},
    )
    assert (code, out) == (1, "")
    assert "timed out" in err


def test_the_closing_message_comes_from_the_transcript_when_not_given(
    tmp_path: Path,
) -> None:
    transcript = tmp_path / "session.jsonl"
    lines = [
        {"type": "user", "message": {"content": "hi"}},
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "a"}]}},
        {
            "type": "assistant",
            "message": {
                "content": [
                    {"type": "tool_use", "name": "Bash"},
                    {"type": "text", "text": HANDOFF},
                ]
            },
        },
    ]
    transcript.write_text("\n".join(json.dumps(line) for line in lines) + "\n{part")
    assert closing_message({"transcript_path": str(transcript)}) == HANDOFF


def test_a_session_the_pm_asked_nothing_of_makes_no_model_call(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    prompts = _stub_model(monkeypatch, Judgement(Verdict.SETTLED, "x"))
    session = _session(tmp_path, PEER_MESSAGE, TEXT)
    code, out, _ = _run(
        monkeypatch, capsys, {**session, "last_assistant_message": HANDOFF}
    )
    assert (code, out, prompts) == (0, "", [])


def test_the_judge_sees_that_the_pm_last_ran_a_summary_restore(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    """Issue 46: the restore, not the summary's next step, is what the PM asked for."""
    prompts = _stub_model(
        monkeypatch, Judgement(Verdict.FOR_PM, "He asked for nothing.")
    )
    session = _session(
        tmp_path,
        pm_prompt("Design slice 432.", "p1"),
        TEXT,
        SUMMARY_RESTORE,
        SLASH_COMMAND_INSTRUCTIONS,
        TEXT,
    )
    code, out, _ = _run(
        monkeypatch, capsys, {**session, "last_assistant_message": RESTORED}
    )

    assert (code, out) == (0, "")
    [prompt] = prompts
    restore = "[2 of 2]\n" + SUMMARY_RESTORE["message"]["content"]
    assert prompt.index("Design slice 432.") < prompt.index(restore)
    assert prompt.index(restore) < prompt.index(RESTORED)


def test_the_judge_is_shown_what_the_pms_yes_answered(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    prompts = _stub_model(monkeypatch, Judgement(Verdict.FOR_PM, "His to say."))
    session = _session(
        tmp_path,
        pm_prompt("where does this stand", "p1"),
        TEXT,
        pm_prompt("yes, go ahead", "p2"),
    )
    _run(monkeypatch, capsys, {**session, "last_assistant_message": HANDOFF})

    (prompt,) = prompts
    answered = prompt.index("What the agent said just before their last message")
    assert answered < prompt.index("Here is the answer.") < prompt.index(HANDOFF)


@pytest.mark.parametrize("broken", BROKEN_HOMES)
def test_a_home_that_cannot_be_found_is_one_stderr_line(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    broken: str,
) -> None:
    def never(prompt: str) -> Judgement:
        raise AssertionError("the home fails before the model is asked")

    monkeypatch.setattr(stand_in_command, "ask_model", never)
    hook_input = {**_asked(tmp_path), "last_assistant_message": HANDOFF}
    BROKEN_HOMES[broken](monkeypatch)

    code, out, err = _run(monkeypatch, capsys, hook_input)

    assert (code, out) == (1, "")
    assert err.startswith("amoeba stand-in: ")
    assert len(err.splitlines()) == 1
