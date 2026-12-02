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
    pm_mid_turn,
    pm_prompt,
    transcript_lines,
    write_transcript,
)

from amoeba.cli import stand_in_command, start_gate_command
from amoeba.cli.stand_in_command import (
    StandInError,
    closing_message,
    run_stand_in,
)
from amoeba.config.home import state_home
from amoeba.operations.stand_in import CHILD_ENV_VAR, Judgement, Verdict, reason_for
from amoeba.operations.start_marker import (
    START_GATE_DIR_NAME,
    StartMarker,
    marker_path,
    read_marker,
)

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


def test_no_handoff_and_a_second_stop_make_no_model_call(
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


def _marker() -> StartMarker | None:
    return read_marker(marker_path(state_home(), SESSION))


def _no_marker_file() -> bool:
    directory = state_home() / START_GATE_DIR_NAME
    return not directory.exists() or list(directory.iterdir()) == []


def test_a_settled_handoff_marks_the_session_with_the_pms_newest_message(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    _stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it."))
    session = _session(
        tmp_path, pm_prompt("Design it.", "p1"), TEXT, pm_prompt("go", "p2"), TEXT
    )

    code, out, _ = _run(
        monkeypatch, capsys, {**session, "last_assistant_message": HANDOFF}
    )

    assert code == 0
    assert json.loads(out)["decision"] == "block"
    assert _marker() == StartMarker(session_id=SESSION, pm_entry_id="p2")


def test_a_message_sent_while_judging_is_in_the_marker(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    """So the gate does not take it for something typed after the marker."""
    asked = pm_prompt("Implement the slice.", "p1")
    session = _session(tmp_path, asked, TEXT)
    monkeypatch.setattr(stand_in_command, "gather_standing", _no_standing)

    def judge_while_the_pm_types(prompt: str) -> Judgement:
        write_transcript(
            Path(session["transcript_path"]),
            asked,
            TEXT,
            pm_mid_turn("and the review", "while-judging"),
        )
        return Judgement(Verdict.SETTLED, "Run it.")

    monkeypatch.setattr(stand_in_command, "ask_model", judge_while_the_pm_types)

    code, _, _ = _run(
        monkeypatch, capsys, {**session, "last_assistant_message": HANDOFF}
    )

    assert code == 0
    assert _marker() == StartMarker(session_id=SESSION, pm_entry_id="while-judging")


def test_a_message_written_after_the_marker_lets_the_gate_pass_a_start(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    """However early it was typed: only what the transcript held counts as seen."""
    _stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it."))
    asked = pm_prompt("Implement the slice.", "p1")
    session = _session(tmp_path, asked, TEXT)
    _run(monkeypatch, capsys, {**session, "last_assistant_message": HANDOFF})
    write_transcript(
        Path(session["transcript_path"]),
        asked,
        TEXT,
        pm_mid_turn("and the review", "written-late"),
    )
    call = {**session, "tool_input": {"command": "sq run p56 264"}}
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(call)))

    code = start_gate_command.main()

    assert (code, capsys.readouterr().out) == (0, "")
    assert _marker() is None


@pytest.mark.parametrize("session_id", [None, "../x"])
def test_without_a_usable_session_id_the_turn_ends(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    session_id: str | None,
) -> None:
    _stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it."))
    hook_input = {**_asked(tmp_path), "last_assistant_message": HANDOFF}
    del hook_input["session_id"]
    if session_id is not None:
        hook_input["session_id"] = session_id

    code, out, err = _run(monkeypatch, capsys, hook_input)

    assert (code, out) == (1, "")
    assert len(err.splitlines()) == 1
    assert _no_marker_file()


def test_a_marker_that_cannot_be_written_ends_the_turn(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    _stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it."))
    (state_home() / START_GATE_DIR_NAME).write_text("in the way", encoding="utf-8")

    code, out, err = _run(
        monkeypatch, capsys, {**_asked(tmp_path), "last_assistant_message": HANDOFF}
    )

    assert (code, out) == (1, "")
    assert len(err.splitlines()) == 1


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


def test_a_question_for_the_pm_writes_no_marker(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    _stub_model(monkeypatch, Judgement(Verdict.FOR_PM, "It starts work."))

    _run(monkeypatch, capsys, {**_asked(tmp_path), "last_assistant_message": HANDOFF})

    assert _no_marker_file()
