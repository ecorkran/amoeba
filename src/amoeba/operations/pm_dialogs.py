"""What a user chose or typed in an answered question dialog (slice 271, D2).

A dialog answer is a ``user`` entry with no ``origin`` whose ``toolUseResult`` holds
``questions`` and ``answers``, seen on 2026-12-14 in 11 entries (Claude Code 2.1.326
to 2.1.334, ``permissionDecision.source`` ``user_temporary``)::

    {"type": "user", "uuid": ..., "timestamp": ...,
     "permissionDecision": {"decision": "accept", "source": "user_temporary"},
     "toolUseResult": {"questions": [{"question", "options": [{"label",
       "description"}], "multiSelect"}], "answers": {question: answer}}}

``annotations`` (per question, ``notes``), ``response`` (typed instead of choosing)
and ``afkTimeoutMs`` (the dialog resolved itself because nobody was there) are as
Claude Code 2.1.325's program names them.

It imports only the standard library, as ``pm_requests`` does.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Final, cast

ENTRY_USER: Final = "user"
PERMISSION_ACCEPT: Final = "accept"
#: A decision's ``source`` that starts with this was a person's.
USER_SOURCE_PREFIX: Final = "user"
#: The answer Claude Code writes when the user gave notes and chose nothing.
NOTES_ONLY: Final = "(notes only)"
#: How several chosen labels are joined into one answer.
CHOICE_JOIN: Final = ", "


def as_dict(value: object) -> dict[str, Any]:
    """``value`` as a dict, or an empty one for any other shape."""
    return cast("dict[str, Any]", value) if isinstance(value, dict) else {}


def _list(value: object) -> list[object]:
    return cast("list[object]", value) if isinstance(value, list) else []


def _text(value: object) -> str:
    """``value`` as stripped text; empty for any other shape."""
    return value.strip() if isinstance(value, str) else ""


@dataclass(frozen=True)
class DialogAnswer:
    """What the user gave a dialog, and the dialog's questions they gave it to."""

    words: str
    question: str


def _answered_result(entry: dict[str, Any]) -> dict[str, Any] | None:
    """The ``toolUseResult`` of a dialog a person answered; ``None`` for any other
    entry."""
    if entry.get("type") != ENTRY_USER or "origin" in entry:
        return None
    result = as_dict(entry.get("toolUseResult"))
    if not isinstance(result.get("questions"), list) or not isinstance(
        result.get("answers"), dict
    ):
        return None
    if "afkTimeoutMs" in result:
        return None
    permission = as_dict(entry.get("permissionDecision"))
    if permission.get("decision") != PERMISSION_ACCEPT:
        return None
    if not _text(permission.get("source")).startswith(USER_SOURCE_PREFIX):
        return None
    return result


def _words_line(answer: str, notes: str) -> str:
    """One question's answer with any notes; the notes alone when nothing was
    chosen."""
    if answer in ("", NOTES_ONLY):
        return notes
    return f"{answer} (notes: {notes})" if notes else answer


def _chosen_descriptions(question: dict[str, Any], answer: str) -> list[str]:
    """The descriptions of the options ``answer`` chose. Typed "Other" text is no
    option's label, so it has none."""
    several = bool(question.get("multiSelect"))
    delimited = f"{CHOICE_JOIN}{answer}{CHOICE_JOIN}"
    found: list[str] = []
    for option in map(as_dict, _list(question.get("options"))):
        label = _text(option.get("label"))
        if not label:
            continue
        # A label may itself hold the separator, so it is matched as a segment.
        chosen = answer == label or (
            several and f"{CHOICE_JOIN}{label}{CHOICE_JOIN}" in delimited
        )
        description = _text(option.get("description"))
        if chosen and description:
            found.append(description)
    return found


def dialog_answer_of(entry: dict[str, Any]) -> DialogAnswer | None:
    """The answer in ``entry``; ``None`` when it is not a person's answer to a dialog
    or holds no words. Lines are numbered when there is more than one question."""
    result = _answered_result(entry)
    if result is None:
        return None
    questions = [as_dict(item) for item in _list(result.get("questions"))]
    answers = as_dict(result.get("answers"))
    annotations = as_dict(result.get("annotations"))
    words: list[str] = []
    asked: list[str] = []
    for number, question in enumerate(questions, start=1):
        key = question.get("question")
        if not isinstance(key, str):
            continue
        mark = f"{number}. " if len(questions) > 1 else ""
        answer = _text(answers.get(key))
        line = _words_line(answer, _text(as_dict(annotations.get(key)).get("notes")))
        if line:
            words.append(f"{mark}{line}")
        descriptions = _chosen_descriptions(question, answer)
        told = f" ({'; '.join(descriptions)})" if descriptions else ""
        asked.append(f"{mark}{key.strip()}{told}")
    response = _text(result.get("response"))
    if response:
        words.append(response)
    if not words:
        return None
    return DialogAnswer("\n".join(words), "\n".join(asked))
