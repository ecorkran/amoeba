"""What each Claude Code hook event says a session is doing (slice 381, D5).

The ``Stop`` event has a function of its own, ``turn_end``: the stand-in judges the
turn's end and reports it.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Final

from amoeba.operations.stand_in import Judgement, handoff_line
from amoeba.store.vocabulary import SessionState

USER_PROMPT_SUBMIT: Final = "UserPromptSubmit"
PRE_TOOL_USE: Final = "PreToolUse"
POST_TOOL_USE: Final = "PostToolUse"
NOTIFICATION: Final = "Notification"
STOP_FAILURE: Final = "StopFailure"

#: The tool whose use is a question dialog.
QUESTION_TOOL: Final = "AskUserQuestion"
#: The type of the notification for a prompt that waits for permission.
PERMISSION_PROMPT: Final = "permission_prompt"

ANSWERED_PREFIX: Final = "Answered: "
API_ERROR_LINE: Final = "The turn ended on an API error"

type HookInput = dict[str, Any]


def _no_line(_hook_input: HookInput) -> str | None:
    return None


def _question(hook_input: HookInput) -> str | None:
    """The dialog's first question; ``None`` when it is missing or not text."""
    try:
        question = hook_input["tool_input"]["questions"][0]["question"]
    except (KeyError, IndexError, TypeError):
        # Another shape than the captured one: the state is still true without it.
        return None
    return question if isinstance(question, str) else None


def _answered(hook_input: HookInput) -> str | None:
    question = _question(hook_input)
    return None if question is None else f"{ANSWERED_PREFIX}{question}"


def _api_error(_hook_input: HookInput) -> str | None:
    return API_ERROR_LINE


#: Where an event that comes in several kinds says which one it is.
_KIND_KEYS: Final = {
    PRE_TOOL_USE: "tool_name",
    POST_TOOL_USE: "tool_name",
    NOTIFICATION: "notification_type",
}
#: D5's table: the event and its kind, the state, and where the line comes from.
_REPORTS: Final[
    dict[tuple[str, str | None], tuple[SessionState, Callable[[HookInput], str | None]]]
] = {
    (USER_PROMPT_SUBMIT, None): (SessionState.WORKING, _no_line),
    (PRE_TOOL_USE, QUESTION_TOOL): (SessionState.WAITING, _question),
    (POST_TOOL_USE, QUESTION_TOOL): (SessionState.WORKING, _answered),
    (NOTIFICATION, PERMISSION_PROMPT): (SessionState.WAITING, _no_line),
    (STOP_FAILURE, None): (SessionState.IDLE, _api_error),
}


def reported_by(hook_input: HookInput) -> tuple[SessionState, str | None] | None:
    """The state and line the event reports, or ``None`` for one that reports none."""
    event = hook_input.get("hook_event_name")
    if not isinstance(event, str):
        return None
    kind = hook_input.get(_KIND_KEYS[event]) if event in _KIND_KEYS else None
    if kind is not None and not isinstance(kind, str):
        return None
    found = _REPORTS.get((event, kind))
    if found is None:
        return None
    state, line_of = found
    return state, line_of(hook_input)


def turn_end(
    judgement: Judgement | None, message: str | None, step_line: str | None = None
) -> tuple[SessionState, str | None]:
    """The state and line a turn's end reports: ``step_line`` for a session that was
    given the next step of its mandate. Of a judgement, only a judgement that sends the
    agent back counts, and it gives the stand-in's own words without the user's it
    quotes. Anything else is read from the closing ``message``, ``None`` when that could
    not be read."""
    if step_line is not None:
        return SessionState.WORKING, step_line
    if judgement is not None and judgement.verdict.sends_back:
        return SessionState.WORKING, _first_line(judgement.text)
    if message is None:
        return SessionState.IDLE, None
    handed_over = handoff_line(message)
    if handed_over is not None:
        return SessionState.WAITING, handed_over
    return SessionState.IDLE, _first_line(message)


def _first_line(text: str) -> str | None:
    """The first line of ``text`` that is not blank."""
    return next((line.strip() for line in text.splitlines() if line.strip()), None)
