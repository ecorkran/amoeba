"""The stand-in's report beside the other hooks', on a hub (slice 381, D4, D5)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from cf_fixtures import DEFAULT_WORKTREE, fake_cf_run

from amoeba.cli import stand_in_command
from amoeba.cli.report_turn_command import REPORT_ENV_VAR, run_report_turn
from amoeba.operations.stand_in import Judgement, Verdict
from amoeba.operations.stand_in_reply import ModelReply
from cli.report_turn_support import (
    SpawnedReports,
    conversation_on,
    joined_hub,
    list_session,
    report_log,
    run_hook,
    shown_on,
)
from cli.stand_in_support import (
    HANDOFF,
    SESSION,
    asked,
    no_standing,
    run_stop,
    stub_model,
)

#: Claude Code's id in the prompts here, so that the stand-in's is told apart.
PROMPTED = "prompted-1"


def _send(monkeypatch: pytest.MonkeyPatch, spawned: SpawnedReports) -> None:
    """Run the child of the last report ``spawned`` was given."""
    monkeypatch.setenv(REPORT_ENV_VAR, json.dumps(spawned.reports[-1]))
    assert run_report_turn(send=True, cf_run=fake_cf_run(DEFAULT_WORKTREE)) == 0
    assert report_log() == []


def _prompt(monkeypatch: pytest.MonkeyPatch, cwd: Path, event: str) -> SpawnedReports:
    hook_input: dict[str, Any] = {
        "hook_event_name": event,
        "cwd": str(cwd),
        "session_id": PROMPTED,
    }
    if event == "PreToolUse":
        questions = [{"question": "Alpha or Beta?"}]
        hook_input |= {
            "tool_name": "AskUserQuestion",
            "tool_input": {"questions": questions},
        }
    return run_hook(monkeypatch, hook_input)[1]


def test_a_session_sent_back_after_it_was_waiting_shows_working(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    with joined_hub(tmp_path) as hub:
        list_session(hub)
        _send(monkeypatch, _prompt(monkeypatch, tmp_path, "PreToolUse"))
        assert shown_on(hub) == ("waiting", "Alpha or Beta?")
        assert conversation_on(hub) == PROMPTED
        stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it."))
        spawned = SpawnedReports()

        hook_input = {**asked(tmp_path), "last_assistant_message": HANDOFF}
        run_stop(monkeypatch, capsys, hook_input, spawned)
        _send(monkeypatch, spawned)

        assert shown_on(hub) == ("working", "Run it.")
        assert conversation_on(hub) == SESSION


def test_a_prompt_sent_while_the_model_is_asked_stays_working(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    with joined_hub(tmp_path) as hub:
        list_session(hub)
        monkeypatch.setattr(stand_in_command, "gather_standing", no_standing)

        def prompted_meanwhile(
            _prompt_text: str, _model: str, _seconds: float
        ) -> ModelReply:
            _send(monkeypatch, _prompt(monkeypatch, tmp_path, "UserPromptSubmit"))
            return ModelReply(Judgement(Verdict.FOR_PM, "His."), None, None)

        monkeypatch.setattr(stand_in_command, "ask_model", prompted_meanwhile)
        spawned = SpawnedReports()

        hook_input = {**asked(tmp_path), "last_assistant_message": HANDOFF}
        run_stop(monkeypatch, capsys, hook_input, spawned)
        assert spawned.said() == [("waiting", HANDOFF)]
        _send(monkeypatch, spawned)

        assert shown_on(hub) == ("working", None)
