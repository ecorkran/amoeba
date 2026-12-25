"""``amoeba init`` writes Amoeba's Claude Code hooks; ``--remove-hooks`` takes them out.

Tests run with ``AMOEBA_HOME`` set, so the settings file is the sandbox one in the
config home, never the real ``~/.claude/settings.json``.
"""

from __future__ import annotations

import json
import re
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
REPORT_TURN: dict[str, Any] = {
    "hooks": [
        {
            "type": "command",
            "command": '"$HOME/.local/bin/amoeba" report-turn',
            "timeout": 10,
        }
    ]
}
ASK = {"matcher": "AskUserQuestion"}
#: D6's entries for each event, as the design writes them, but for the stand-in's.
QUIET_ENTRIES: dict[str, list[dict[str, Any]]] = {
    "UserPromptSubmit": [RECORD_SAID, REPORT_TURN],
    "PreToolUse": [{**ASK, **REPORT_TURN}],
    "PostToolUse": [{**ASK, **RECORD_SAID}, {**ASK, **REPORT_TURN}],
    "Notification": [{"matcher": "permission_prompt", **REPORT_TURN}],
    "StopFailure": [REPORT_TURN],
}
HOOK_INPUTS = Path(__file__).parents[1] / "fixtures" / "hooks"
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


def test_init_writes_each_events_entries_in_order_into_a_missing_file(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["init"]) == EXIT_OK

    assert _read() == {"hooks": WANTED_ENTRIES}
    said = capsys.readouterr().out
    assert "stand-in, record-said and report-turn added or updated" in said
    hooks = _read()["hooks"]
    del hooks["Stop"]
    assert hooks == QUIET_ENTRIES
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
    assert settings["hooks"]["Stop"] == [MONITOR_STOP, *WANTED_ENTRIES["Stop"]]
    # The start gate is replaced; the other tool's entry stays.
    assert settings["hooks"]["PreToolUse"] == [
        MONITOR_PRE,
        *QUIET_ENTRIES["PreToolUse"],
    ]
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
        *WANTED_ENTRIES["Stop"],
    ]


def test_remove_hooks_takes_out_only_amoeba(
    capsys: pytest.CaptureFixture[str],
) -> None:
    _write({"hooks": {"Stop": [MONITOR_STOP]}})
    apply_hooks(claude_settings_path(), install=True)

    assert main(["init", "--remove-hooks"]) == EXIT_OK

    assert _read() == {"hooks": {"Stop": [MONITOR_STOP]}}
    assert (
        "stand-in, record-said and report-turn removed from" in capsys.readouterr().out
    )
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

    assert _read()["hooks"]["UserPromptSubmit"] == QUIET_ENTRIES["UserPromptSubmit"]


@pytest.mark.parametrize("event", list(WANTED_ENTRIES))
def test_another_tools_hooks_stay_through_a_write_and_a_removal(event: str) -> None:
    _write({"hooks": {event: [MONITOR_PRE]}})

    apply_hooks(claude_settings_path(), install=True)
    assert _read()["hooks"][event] == [MONITOR_PRE, *WANTED_ENTRIES[event]]

    apply_hooks(claude_settings_path(), install=False)
    assert _read() == {"hooks": {event: [MONITOR_PRE]}}


def test_a_retired_start_gate_entry_is_stale_until_init_takes_it_out() -> None:
    apply_hooks(claude_settings_path(), install=True)
    settings = _read()
    settings["hooks"]["PreToolUse"].insert(0, RETIRED_START_GATE)
    _write(settings)
    assert stale_events(claude_settings_path()) == ["PreToolUse"]

    assert main(["init"]) == EXIT_OK

    assert _read()["hooks"]["PreToolUse"] == QUIET_ENTRIES["PreToolUse"]
    assert stale_events(claude_settings_path()) == []


def test_a_start_gate_beside_another_tools_entry_is_replaced_and_the_other_stays() -> (
    None
):
    _write({"hooks": {"PreToolUse": [RETIRED_START_GATE, MONITOR_PRE]}})

    apply_hooks(claude_settings_path(), install=True)

    assert _read()["hooks"]["PreToolUse"] == [
        MONITOR_PRE,
        *WANTED_ENTRIES["PreToolUse"],
    ]


@pytest.mark.parametrize("event", ["UserPromptSubmit", "PostToolUse"])
@pytest.mark.parametrize("missing", [0, 1])
def test_an_event_missing_one_of_its_two_entries_is_stale(
    event: str, missing: int
) -> None:
    apply_hooks(claude_settings_path(), install=True)
    settings = _read()
    del settings["hooks"][event][missing]
    _write(settings)

    assert stale_events(claude_settings_path()) == [event]


def test_the_notification_entry_runs_for_a_permission_prompt_alone() -> None:
    [entry] = WANTED_ENTRIES["Notification"]

    def runs_for(name: str) -> bool:
        text = (HOOK_INPUTS / f"{name}.json").read_text(encoding="utf-8")
        captured: dict[str, str] = json.loads(text)
        # Claude Code matches the whole of the notification's type.
        return bool(re.fullmatch(entry["matcher"], captured["notification_type"]))

    assert runs_for("notification_permission_prompt")
    assert not runs_for("notification_idle_prompt")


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
    assert f"{', '.join(WANTED_ENTRIES)} hook missing or out of date" in said
    assert "run `amoeba init`" in said


def test_status_is_quiet_when_the_hooks_are_current(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main(["init"])
    capsys.readouterr()

    warn_stale_hooks()

    assert "amoeba init" not in capsys.readouterr().err
