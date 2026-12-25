"""What the ``stand-in`` hook reads of its own input: the transcript it names and the
agent's closing message."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from amoeba.operations.pm_requests import last_agent_words, transcript_newest_first


class StandInError(Exception):
    """The judgement could not be made; the turn ends as it would have."""


def transcript_path(hook_input: dict[str, Any]) -> Path | None:
    """The session transcript the hook names, or ``None`` when it names none."""
    path = hook_input.get("transcript_path")
    return Path(path) if isinstance(path, str) else None


def closing_message(hook_input: dict[str, Any]) -> str:
    """The agent's closing message, from the hook's field or its transcript."""
    direct = hook_input.get("last_assistant_message")
    if isinstance(direct, str) and direct.strip():
        return direct
    path = transcript_path(hook_input)
    if path is None:
        raise StandInError("the hook gave no closing message and no transcript path")
    return last_agent_words(transcript_newest_first(path)) or ""
