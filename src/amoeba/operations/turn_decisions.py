"""What the stand-in has already decided in the turn that is ending.

Read from the session's transcript, so there is no state to keep or clear. Claude Code
writes each reason a ``Stop`` hook gave as a ``user`` entry with no ``origin``, whose
content is ``Stop hook feedback:`` and the reason (seen on 2026-12-23).

A turn begins at the newest ``user`` entry with an ``origin``: a message of the user's,
a peer's message or a task notification. One that arrives while the agent works is an
``attachment`` and does not start a turn, so the count goes on past it.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any, Final, cast

from amoeba.operations.pm_dialogs import ENTRY_USER
from amoeba.operations.pm_dialogs import as_dict as _dict
from amoeba.operations.pm_requests import ENTRY_ASSISTANT, session_entries
from amoeba.operations.stand_in import REASON_PREFIX, REASON_SUFFIX

BLOCK_TOOL_USE: Final = "tool_use"
#: The most decisions the stand-in gives in one turn. At the limit the turn ends and
#: the user sees the question.
MAX_DECISIONS_PER_TURN: Final = 5


@dataclass(frozen=True)
class TurnDecisions:
    """The stand-in's decisions in one turn, oldest first."""

    texts: tuple[str, ...]
    #: Whether the agent has used a tool since the last of them. One that only talked
    #: has declined the decision, or asked again.
    worked_since: bool

    def may_decide(self, *, continuing: bool) -> bool:
        """Whether the stand-in may judge this end of the turn.

        ``continuing`` is Claude Code's word that a ``Stop`` hook already sent the
        agent back. With no decision found to go with it, nothing can be counted, so
        the turn ends: that is what keeps the hook from looping.
        """
        if not self.texts:
            return not continuing
        return self.worked_since and len(self.texts) < MAX_DECISIONS_PER_TURN


def _decision_text(entry: dict[str, Any]) -> str | None:
    """The stand-in's decision this entry gave the agent; ``None`` for any other."""
    if entry.get("type") != ENTRY_USER:
        return None
    content = _dict(entry.get("message")).get("content")
    if not isinstance(content, str) or REASON_PREFIX not in content:
        return None
    return content.partition(REASON_PREFIX)[2].partition(REASON_SUFFIX)[0]


def _uses_tool(entry: dict[str, Any]) -> bool:
    if entry.get("type") != ENTRY_ASSISTANT:
        return False
    content = _dict(entry.get("message")).get("content")
    if not isinstance(content, list):
        return False
    blocks = cast("list[object]", content)
    return any(_dict(block).get("type") == BLOCK_TOOL_USE for block in blocks)


def _begins_turn(entry: dict[str, Any]) -> bool:
    return entry.get("type") == ENTRY_USER and bool(entry.get("origin"))


def turn_decisions(newest_first: Iterable[str]) -> TurnDecisions:
    """The stand-in's decisions since the turn began."""
    texts: list[str] = []
    worked_since = False
    for entry in session_entries(newest_first):
        if _begins_turn(entry):
            break
        text = _decision_text(entry)
        if text is not None:
            texts.append(text)
        elif not texts and _uses_tool(entry):
            worked_since = True
    texts.reverse()
    return TurnDecisions(tuple(texts), worked_since)
