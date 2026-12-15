"""``amoeba init`` writes Amoeba's Claude Code hooks; ``--remove-hooks`` takes them out.

Tests run with ``AMOEBA_HOME`` set, so the settings file is the sandbox one in the
config home, never the real ``~/.claude/settings.json``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from amoeba.cli.claude_hooks import (
    BACKUP_SUFFIX,
    WANTED_ENTRIES,
    apply_hooks,
    stale_events,
)
from amoeba.cli.commands import warn_stale_hooks
from amoeba.cli.main import EXIT_ERROR, EXIT_OK, main
from amoeba.config.home import claude_settings_path, config_home

MONITOR_STOP: dict[str, Any] = {
    "matcher": "*",
    "hooks": [{"type": "command", "command": "node monitor.js Stop"}],
}
MONITOR_PRE: dict[str, Any] = {
    "matcher": "*",
    "hooks": [{"type": "command", "command": "node monitor.js PreToolUse"}],
}
#: How the stand-in was added by hand before ``init`` wrote hooks.
HAND_STAND_IN: dict[str, Any] = {
    "hooks": [
        {
            "type": "command",
            "command": '"$HOME/.local/bin/amoeba" stand-in',
            "timeout": 99,
        }
    ]
}
#: D1's entry, as the design writes it.
RECORD_SAID: dict[str, Any] = {
    "hooks": [
        {
            "type": "command",
            "command": '"$HOME/.local/bin/amoeba" record-said',
            "timeout": 10,
        }
    ]
}
#: The start gate's entry, as releases up to 0.3.0 wrote it.
RETIRED_START_GATE: dict[str, Any] = {
    "matcher": "Bash",
    "hooks": [{"type": "command", "command": "amoeba-start-gate", "timeout": 10}],
}


def _write(document: dict[str, Any]) -> Path:
    path = claude_settings_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def _read() -> dict[str, Any]:
    return json.loads(claude_settings_path().read_text(encoding="utf-8"))


def test_the_sandbox_never_points_at_the_real_settings() -> None:
    assert claude_settings_path().parent == config_home()


def test_init_writes_every_entry_into_a_missing_file(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["init"]) == EXIT_OK

    assert _read() == {"hooks": {k: [v] for k, v in WANTED_ENTRIES.items()}}
    assert "stand-in and record-said added or updated" in capsys.readouterr().out
    hooks = _read()["hooks"]
    assert sorted(hooks) == ["PostToolUse", "Stop", "UserPromptSubmit"]
    assert hooks["UserPromptSubmit"] == [RECORD_SAID]
    assert hooks["PostToolUse"] == [{"matcher": "AskUserQuestion", **RECORD_SAID}]
    assert stale_events(claude_settings_path()) == []


def test_other_hooks_and_settings_are_kept_and_old_entries_replaced() -> None:
    _write(
        {
            "model": "opus",
            "hooks": {
                "Stop": [MONITOR_STOP, HAND_STAND_IN],
                "PreToolUse": [MONITOR_PRE, RETIRED_START_GATE],
                "SessionStart": [MONITOR_STOP],
            },
        }
    )

    assert apply_hooks(claude_settings_path(), install=True)

    settings = _read()
    assert settings["model"] == "opus"
    assert settings["hooks"]["Stop"] == [MONITOR_STOP, WANTED_ENTRIES["Stop"]]
    assert settings["hooks"]["PreToolUse"] == [MONITOR_PRE]  # the start gate is gone
    assert settings["hooks"]["SessionStart"] == [MONITOR_STOP]
    kept = claude_settings_path().with_name(claude_settings_path().name + BACKUP_SUFFIX)
    assert json.loads(kept.read_text(encoding="utf-8"))["hooks"]["Stop"][1] == (
        HAND_STAND_IN
    )


def test_a_second_run_changes_nothing(capsys: pytest.CaptureFixture[str]) -> None:
    _write({"hooks": {"Stop": [MONITOR_STOP]}})
    assert apply_hooks(claude_settings_path(), install=True)
    before = claude_settings_path().read_text(encoding="utf-8")

    assert main(["init"]) == EXIT_OK

    assert claude_settings_path().read_text(encoding="utf-8") == before
    assert "hooks are already in" in capsys.readouterr().out


def test_an_entry_mixed_into_another_group_loses_only_amoeba_hooks() -> None:
    mixed = {"hooks": [*MONITOR_STOP["hooks"], *HAND_STAND_IN["hooks"]]}
    _write({"hooks": {"Stop": [mixed]}})

    apply_hooks(claude_settings_path(), install=True)

    assert _read()["hooks"]["Stop"] == [
        {"hooks": MONITOR_STOP["hooks"]},
        WANTED_ENTRIES["Stop"],
    ]


def test_remove_hooks_takes_out_only_amoeba(
    capsys: pytest.CaptureFixture[str],
) -> None:
    _write({"hooks": {"Stop": [MONITOR_STOP]}})
    apply_hooks(claude_settings_path(), install=True)

    assert main(["init", "--remove-hooks"]) == EXIT_OK

    assert _read() == {"hooks": {"Stop": [MONITOR_STOP]}}
    assert "stand-in and record-said removed from" in capsys.readouterr().out
    assert stale_events(claude_settings_path()) == list(WANTED_ENTRIES)


def test_a_longer_command_name_is_not_amoebas() -> None:
    other = {"hooks": [{"type": "command", "command": "amoeba record-saidX"}]}
    _write({"hooks": {"UserPromptSubmit": [other]}})

    assert main(["init", "--remove-hooks"]) == EXIT_OK

    assert _read()["hooks"]["UserPromptSubmit"] == [other]


def test_a_hand_written_record_said_entry_is_replaced_not_duplicated() -> None:
    by_hand = {
        "hooks": [{"type": "command", "command": "amoeba record-said", "timeout": 99}]
    }
    _write({"hooks": {"UserPromptSubmit": [by_hand]}})

    assert apply_hooks(claude_settings_path(), install=True)

    assert _read()["hooks"]["UserPromptSubmit"] == [WANTED_ENTRIES["UserPromptSubmit"]]


@pytest.mark.parametrize("event", ["UserPromptSubmit", "PostToolUse"])
def test_another_tools_hooks_stay_through_a_write_and_a_removal(event: str) -> None:
    _write({"hooks": {event: [MONITOR_PRE]}})

    apply_hooks(claude_settings_path(), install=True)
    assert _read()["hooks"][event] == [MONITOR_PRE, WANTED_ENTRIES[event]]

    apply_hooks(claude_settings_path(), install=False)
    assert _read() == {"hooks": {event: [MONITOR_PRE]}}


def test_a_retired_start_gate_entry_is_stale_until_init_takes_it_out() -> None:
    _write({"hooks": {"PreToolUse": [MONITOR_PRE, RETIRED_START_GATE]}})
    assert stale_events(claude_settings_path()) == [*WANTED_ENTRIES, "PreToolUse"]

    assert main(["init"]) == EXIT_OK

    assert _read()["hooks"]["PreToolUse"] == [MONITOR_PRE]
    assert stale_events(claude_settings_path()) == []


def test_bad_json_is_reported_and_left_alone(
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = claude_settings_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{not json", encoding="utf-8")

    assert main(["init"]) == EXIT_ERROR

    assert path.read_text(encoding="utf-8") == "{not json"
    assert "ClaudeSettingsError" in capsys.readouterr().err


def test_status_warns_when_the_hooks_are_missing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main(["init"])
    capsys.readouterr()
    apply_hooks(claude_settings_path(), install=False)

    warn_stale_hooks()

    said = capsys.readouterr().err
    assert "Stop, UserPromptSubmit, PostToolUse hook missing or out of date" in said
    assert "run `amoeba init`" in said


def test_status_is_quiet_when_the_hooks_are_current(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main(["init"])
    capsys.readouterr()

    warn_stale_hooks()

    assert "amoeba init" not in capsys.readouterr().err
