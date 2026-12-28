"""Amoeba's Claude Code hooks: write them into the settings, check them, remove them.

Amoeba has three hooks. The stand-in runs on ``Stop``. ``record-said`` records what the
user types or chooses, on ``UserPromptSubmit`` and on ``PostToolUse`` of a question
dialog. ``report-turn`` reports what the session is doing, on those two events, on
``PreToolUse`` of a question dialog, on the ``Notification`` of a permission prompt and
on ``StopFailure``; the stand-in reports the turn's end. ``amoeba init`` writes them;
``amoeba init --remove-hooks`` takes them out.

Only Amoeba's own hook entries are touched: every other hook, and every other setting,
is left exactly as it was. Amoeba's entries are recognised by their command, so an entry
added by hand or by an older release is replaced, not duplicated. That covers the start
gate (``PreToolUse`` on ``Bash``) of releases up to 0.3.0, which is gone.
"""

from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path
from typing import Any, Final

from amoeba.cli.record_said_command import RECORD_SAID_COMMAND
from amoeba.cli.report_turn_command import REPORT_TURN_COMMAND
from amoeba.cli.stand_in_case import STAND_IN_TIMEOUT
from amoeba.cli.stand_in_command import STAND_IN_COMMAND
from amoeba.cli.turn_events import (
    NOTIFICATION,
    PERMISSION_PROMPT,
    POST_TOOL_USE,
    PRE_TOOL_USE,
    QUESTION_TOOL,
    STOP_FAILURE,
    USER_PROMPT_SUBMIT,
)

#: Where ``uv tool install`` puts the executables. Hooks name the full path because
#: a hook's ``PATH`` is not always the login shell's.
HOOK_BIN: Final = "$HOME/.local/bin"
HOOKS_KEY: Final = "hooks"
#: Kept beside the settings file: the copy taken before the last change Amoeba made.
#: One file, overwritten each time, so it never grows.
BACKUP_SUFFIX: Final = ".amoeba-backup"

#: The tool whose use is a question dialog: its answer fires no ``UserPromptSubmit``.
QUESTION_TOOL_MATCHER: Final = QUESTION_TOOL
#: ``Notification`` is matched on its type: an idle prompt's runs nothing.
PERMISSION_PROMPT_MATCHER: Final = PERMISSION_PROMPT
#: The two that only start a child; the stand-in, which waits for a model, has its own.
RECORD_SAID_TIMEOUT: Final = 10
REPORT_TURN_TIMEOUT: Final = 10


def _entry(command: str, timeout: int, matcher: str | None = None) -> dict[str, Any]:
    hook = {
        "type": "command",
        "command": f'"{HOOK_BIN}/amoeba" {command}',
        "timeout": timeout,
    }
    matched = {} if matcher is None else {"matcher": matcher}
    return {**matched, "hooks": [hook]}


def _record_said(matcher: str | None = None) -> dict[str, Any]:
    return _entry(RECORD_SAID_COMMAND, RECORD_SAID_TIMEOUT, matcher)


def _report_turn(matcher: str | None = None) -> dict[str, Any]:
    return _entry(REPORT_TURN_COMMAND, REPORT_TURN_TIMEOUT, matcher)


#: Each hook event Amoeba uses, with the entries it wants there, in order.
WANTED_ENTRIES: Final[dict[str, list[dict[str, Any]]]] = {
    "Stop": [_entry(STAND_IN_COMMAND, STAND_IN_TIMEOUT)],
    USER_PROMPT_SUBMIT: [_record_said(), _report_turn()],
    PRE_TOOL_USE: [_report_turn(QUESTION_TOOL_MATCHER)],
    POST_TOOL_USE: [
        _record_said(QUESTION_TOOL_MATCHER),
        _report_turn(QUESTION_TOOL_MATCHER),
    ],
    NOTIFICATION: [_report_turn(PERMISSION_PROMPT_MATCHER)],
    STOP_FAILURE: [_report_turn()],
}

#: A hook command that is Amoeba's, however it was written (full path or bare name).
_AMOEBA_COMMAND: Final = re.compile(
    rf'amoeba"?\s+(?:{STAND_IN_COMMAND}|{RECORD_SAID_COMMAND}|{REPORT_TURN_COMMAND})\b'
    r"|amoeba-start-gate\b"
)


class ClaudeSettingsError(Exception):
    """The Claude Code settings file cannot be read or is not the expected shape."""


def wanted_commands() -> tuple[str, ...]:
    """The command each wanted entry runs, once each, in the entries' order."""
    named = (
        hook["command"].split()[-1]
        for entries in WANTED_ENTRIES.values()
        for entry in entries
        for hook in entry["hooks"]
    )
    return tuple(dict.fromkeys(named))


def _is_amoeba_hook(hook: Any) -> bool:
    return isinstance(hook, dict) and bool(
        _AMOEBA_COMMAND.search(str(hook.get("command", "")))  # pyright: ignore[reportUnknownMemberType, reportUnknownArgumentType]
    )


def read_settings(path: Path) -> dict[str, Any]:
    """The settings document; an empty one when the file does not exist."""
    if not path.exists():
        return {}
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ClaudeSettingsError(f"{path} is not valid JSON: {error}") from error
    if not isinstance(document, dict):
        raise ClaudeSettingsError(f"{path} does not hold a JSON object")
    return document  # pyright: ignore[reportUnknownVariableType]


def _event_groups(settings: dict[str, Any], event: str, path: Path) -> list[Any]:
    hooks = settings.get(HOOKS_KEY, {})
    if not isinstance(hooks, dict):
        raise ClaudeSettingsError(f'{path}: "{HOOKS_KEY}" is not an object')
    groups = hooks.get(event, [])  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
    if not isinstance(groups, list):
        raise ClaudeSettingsError(f'{path}: "{HOOKS_KEY}.{event}" is not a list')
    return groups  # pyright: ignore[reportUnknownVariableType]


def _without_amoeba(groups: list[Any]) -> list[Any]:
    """The groups with Amoeba's hooks taken out; a group left empty is dropped."""
    kept: list[Any] = []
    for group in groups:
        if not isinstance(group, dict) or not isinstance(group.get("hooks"), list):  # pyright: ignore[reportUnknownMemberType]
            kept.append(group)
            continue
        hooks = [hook for hook in group["hooks"] if not _is_amoeba_hook(hook)]  # pyright: ignore[reportUnknownVariableType]
        if hooks:
            kept.append({**group, "hooks": hooks})
    return kept


def _changed(settings: dict[str, Any], path: Path, *, install: bool) -> dict[str, Any]:
    """The settings with Amoeba's entries rewritten (install) or removed."""
    hooks = dict(settings.get(HOOKS_KEY, {}))
    for event, entries in WANTED_ENTRIES.items():
        groups = _without_amoeba(_event_groups(settings, event, path))
        if install:
            groups.extend(entries)
        if groups:
            hooks[event] = groups
        else:
            hooks.pop(event, None)
    result = dict(settings)
    if hooks:
        result[HOOKS_KEY] = hooks
    else:
        result.pop(HOOKS_KEY, None)
    return result


def stale_events(path: Path) -> list[str]:
    """The hook events whose Amoeba entries are not the wanted ones: one is missing or
    differs, or a retired one is still there."""
    settings = read_settings(path)
    return [
        event
        for event, entries in WANTED_ENTRIES.items()
        if [g for g in _event_groups(settings, event, path) if _is_amoeba_group(g)]
        != entries
    ]


def _is_amoeba_group(group: Any) -> bool:
    return isinstance(group, dict) and any(
        _is_amoeba_hook(hook)
        for hook in group.get("hooks", [])  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
    )


def _write(path: Path, settings: dict[str, Any]) -> None:
    """Back the old file up, then replace it in one step."""
    if path.exists():
        shutil.copy2(path, path.with_name(path.name + BACKUP_SUFFIX))
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".amoeba-tmp")
    temporary.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def apply_hooks(path: Path, *, install: bool) -> bool:
    """Install or remove Amoeba's hooks in ``path``; whether the file changed.

    Raises:
        ClaudeSettingsError: the file is not valid JSON or not the expected shape.
    """
    settings = read_settings(path)
    updated = _changed(settings, path, install=install)
    if updated == settings:
        return False
    _write(path, updated)
    return True
