"""What the ``stand-in`` hook's tests share: a session's hook input, a model that
answers as told, and a run whose report child is never started."""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any

import pytest
from ps_fakes import fake_ps
from transcript_entries import TEXT, pm_prompt, transcript_lines

from amoeba.cli import stand_in_command
from amoeba.cli.stand_in_command import run_stand_in
from amoeba.operations.stand_in import Judgement
from amoeba.operations.stand_in_reply import ModelReply
from cli.report_turn_support import SpawnedReports

SESSION = "3f2a9c1e-0000-4000-8000-000000000001"
HANDOFF = "Want me to run the task review too?"


def no_standing(_cwd: Path) -> str:
    """``gather_standing`` for a test that is not about the standing answers."""
    return ""


def session_input(tmp_path: Path, *entries: dict[str, Any]) -> dict[str, Any]:
    """The hook's input for a session whose transcript holds ``entries``."""
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("\n".join(transcript_lines(*entries)), encoding="utf-8")
    return {
        "session_id": SESSION,
        "cwd": str(tmp_path),
        "transcript_path": str(transcript),
    }


def asked(tmp_path: Path) -> dict[str, Any]:
    """The hook's input for a session where the PM asked for work."""
    return session_input(tmp_path, pm_prompt("Implement the slice.", "p1"), TEXT)


def run_stop(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    hook_input: dict[str, Any] | str,
    spawner: SpawnedReports | None = None,
) -> tuple[int, str, str]:
    text = hook_input if isinstance(hook_input, str) else json.dumps(hook_input)
    monkeypatch.setattr("sys.stdin", io.StringIO(text))
    code = run_stand_in(spawner=spawner or SpawnedReports(), ps_runner=fake_ps())
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def stub_model(monkeypatch: pytest.MonkeyPatch, judgement: Judgement) -> list[str]:
    prompts: list[str] = []

    def fake(prompt: str, model: str, seconds: float) -> ModelReply:
        prompts.append(prompt)
        return ModelReply(judgement, None, None)

    monkeypatch.setattr(stand_in_command, "ask_model", fake)
    monkeypatch.setattr(stand_in_command, "gather_standing", no_standing)
    return prompts
