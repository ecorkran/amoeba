"""``amoeba-start-gate``: what it refuses, when the marker ends, and its failures."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from broken_homes import BROKEN_HOMES
from live_environment import process_environment
from process_containment import contained_popen
from transcript_entries import (
    CUT_MID_CHARACTER,
    HOOK_FEEDBACK,
    PEER_MESSAGE,
    TASK_NOTIFICATION,
    TEXT,
    TOOL_USE,
    pm_harness_only,
    pm_image_only,
    pm_mid_turn,
    pm_prompt,
    write_transcript,
)

from amoeba.cli.start_gate_command import main
from amoeba.config.home import state_home
from amoeba.operations.start_marker import write_marker

SESSION = "3f2a9c1e-0000-4000-8000-000000000001"
#: The uuid of the user's message that was newest when the marker was written.
ASKED = "asked"
START = "sq run p56 264"
PROBE_TIMEOUT_SECONDS = 60


def _transcript(tmp_path: Path, *newer: dict[str, Any], tail: bytes = b"") -> Path:
    """The user's request, the agent's work, then ``newer``."""
    return write_transcript(
        tmp_path / "session.jsonl",
        pm_prompt("Design slice 264.", ASKED),
        TEXT,
        *newer,
        tail=tail,
    )


def _hook_input(transcript: Path, command: str) -> dict[str, Any]:
    return {
        "session_id": SESSION,
        "transcript_path": str(transcript),
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": command, "description": "Run it"},
    }


def _mark() -> Path:
    return write_marker(state_home(), SESSION, ASKED)


def _run(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], raw: str
) -> tuple[int, str, str]:
    monkeypatch.setattr("sys.stdin", io.StringIO(raw))
    code = main()
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def _ask(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    transcript: Path,
    command: str = START,
) -> tuple[int, str, str]:
    return _run(monkeypatch, capsys, json.dumps(_hook_input(transcript, command)))


def _assert_denied(result: tuple[int, str, str], command: str = START) -> None:
    code, out, err = result
    assert (code, err) == (0, "")
    decision = json.loads(out)["hookSpecificOutput"]
    assert decision["hookEventName"] == "PreToolUse"
    assert decision["permissionDecision"] == "deny"
    reason = decision["permissionDecisionReason"]
    assert f"`{command}` starts new work" in reason
    assert "Only the user's own words start work" in reason


def test_without_a_marker_a_start_command_runs(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    assert _ask(monkeypatch, capsys, _transcript(tmp_path)) == (0, "", "")


@pytest.mark.parametrize("command", [START, 'cd x && uv run sq run p56 "264"'])
def test_a_start_command_is_refused_while_the_marker_stands(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    command: str,
) -> None:
    marker = _mark()

    result = _ask(monkeypatch, capsys, _transcript(tmp_path, TOOL_USE), command)

    _assert_denied(result, command)
    assert marker.exists()


@pytest.mark.parametrize(
    "command", ["sq run --resume id", "sq review list", "cf status", "ls"]
)
def test_another_command_runs_and_the_marker_stands(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    command: str,
) -> None:
    marker = _mark()

    result = _ask(monkeypatch, capsys, _transcript(tmp_path), command)

    assert result == (0, "", "")
    assert marker.exists()


@pytest.mark.parametrize(
    "newer",
    [
        pm_prompt("run it", "new"),
        pm_mid_turn("run it", "new"),
        pm_image_only("new"),
        pm_prompt("run\u2028it", "new"),
    ],
    ids=["typed", "queued", "image-only", "u2028"],
)
def test_the_users_next_message_ends_the_marker(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    newer: dict[str, Any],
) -> None:
    marker = _mark()

    result = _ask(monkeypatch, capsys, _transcript(tmp_path, newer, TOOL_USE))

    assert result == (0, "", "")
    assert not marker.exists()


@pytest.mark.parametrize(
    "newer",
    [TASK_NOTIFICATION, PEER_MESSAGE, HOOK_FEEDBACK, pm_harness_only("new")],
    ids=["task", "peer", "hook", "harness-only"],
)
def test_what_the_user_did_not_type_does_not_end_the_marker(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    newer: dict[str, Any],
) -> None:
    marker = _mark()

    result = _ask(monkeypatch, capsys, _transcript(tmp_path, newer))

    _assert_denied(result)
    assert marker.exists()


def test_a_line_cut_inside_a_character_leaves_the_refusal_standing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    _mark()
    transcript = _transcript(tmp_path, tail=CUT_MID_CHARACTER)

    _assert_denied(_ask(monkeypatch, capsys, transcript))


def test_a_transcript_with_no_message_of_the_users_is_refused(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    marker = _mark()
    transcript = write_transcript(tmp_path / "session.jsonl", PEER_MESSAGE, TEXT)

    _assert_denied(_ask(monkeypatch, capsys, transcript))
    assert marker.exists()


def _assert_failed(result: tuple[int, str, str]) -> None:
    code, out, err = result
    assert (code, out) == (1, "")
    assert err.startswith("amoeba-start-gate: ")
    assert len(err.splitlines()) == 1


def test_a_bad_marker_file_is_removed_and_reported(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    marker = _mark()
    marker.write_text("{not json", encoding="utf-8")

    result = _ask(monkeypatch, capsys, _transcript(tmp_path))

    _assert_failed(result)
    assert "is not JSON" in result[2]
    assert "the file was deleted" in result[2]
    assert not marker.exists()


def test_a_bad_marker_that_cannot_be_removed_is_reported_with_both_causes(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    marker = _mark()
    marker.write_text("{not json", encoding="utf-8")

    def refuse_to_delete(path: Path) -> None:
        raise PermissionError("not permitted")

    monkeypatch.setattr("amoeba.cli.start_gate_command.delete_marker", refuse_to_delete)

    result = _ask(monkeypatch, capsys, _transcript(tmp_path))

    _assert_failed(result)
    assert "is not JSON" in result[2]
    assert "could not be deleted: not permitted" in result[2]
    assert marker.exists()


def test_a_newest_message_with_no_uuid_leaves_the_refusal_standing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    marker = _mark()
    newer = pm_prompt("run it", "new")
    del newer["uuid"]

    _assert_denied(_ask(monkeypatch, capsys, _transcript(tmp_path, newer)))
    assert marker.exists()


def _without(hook_input: dict[str, Any], name: str) -> str:
    return json.dumps({key: value for key, value in hook_input.items() if key != name})


#: Each turns a good hook input into one the gate cannot use.
BROKEN_INPUTS: dict[str, Callable[[dict[str, Any]], str]] = {
    "not-json": lambda call: "{not json",
    "not-object": lambda call: "[]",
    "no-command": lambda call: json.dumps({**call, "tool_input": {}}),
    "no-tool-input": lambda call: _without(call, "tool_input"),
    "no-session": lambda call: _without(call, "session_id"),
    "no-transcript-path": lambda call: _without(call, "transcript_path"),
    "unusable-session": lambda call: json.dumps({**call, "session_id": "../x"}),
}


@pytest.mark.parametrize("broken", BROKEN_INPUTS)
def test_bad_input_is_reported_and_the_command_runs(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    broken: str,
) -> None:
    _mark()
    call = _hook_input(_transcript(tmp_path), START)

    _assert_failed(_run(monkeypatch, capsys, BROKEN_INPUTS[broken](call)))


def test_a_missing_transcript_is_reported_and_the_marker_stands(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    marker = _mark()

    _assert_failed(_ask(monkeypatch, capsys, tmp_path / "gone.jsonl"))
    assert marker.exists()


@pytest.mark.parametrize("broken", BROKEN_HOMES)
def test_an_unusable_home_is_reported_and_the_command_runs(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    broken: str,
) -> None:
    transcript = _transcript(tmp_path)
    BROKEN_HOMES[broken](monkeypatch)

    _assert_failed(_ask(monkeypatch, capsys, transcript))


#: Runs the gate on stdin, then names the heavy modules the process imported.
IMPORT_PROBE = """\
import json, sys
from amoeba.cli.start_gate_command import main

code = main()
heavy = [name for name in ("pydantic", "yaml", "sqlite3") if name in sys.modules]
print(json.dumps({"exit": code, "imported": heavy}))
"""


def test_the_gate_imports_no_heavy_module(tmp_path: Path) -> None:
    call = _hook_input(_transcript(tmp_path), START)
    child = contained_popen(
        [sys.executable, "-c", IMPORT_PROBE],
        cwd=tmp_path,
        env=process_environment(os.environ, AMOEBA_HOME=str(tmp_path / "home")),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    out, err = child.communicate(json.dumps(call), timeout=PROBE_TIMEOUT_SECONDS)

    assert (child.returncode, err) == (0, "")
    assert json.loads(out) == {"exit": 0, "imported": []}
