"""What the stand-in has already decided in the turn that is ending.

Read from the session's transcript, so there is no state to keep or clear. Claude Code
writes each reason a ``Stop`` hook gave as a ``user`` entry with no ``origin``, whose
content is ``Stop hook feedback:`` and the reason (seen on 2026-12-23).

A turn begins at the newest ``user`` entry with an ``origin``: a message of the user's,
a peer's message or a task notification. One that arrives while the agent works is an
``attachment`` and does not start a turn, so the count goes on past it.

A step that the hook gave a session carrying on with a plan (slice 325, D6) begins a
turn too. Its entry is a reason of the hook's as a decision's is, told by its own words.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Final, cast

from amoeba.operations.mandate_texts import STEP_PREFIX
from amoeba.operations.pm_dialogs import ENTRY_USER
from amoeba.operations.pm_dialogs import as_dict as _dict
from amoeba.operations.pm_requests import ENTRY_ASSISTANT, session_entries
from amoeba.operations.stand_in import REASON_PREFIX, REASON_SUFFIX, case_named

BLOCK_TOOL_USE: Final = "tool_use"
#: The most decisions the stand-in gives in one turn. At the limit the turn ends and
#: the user sees the question.
MAX_DECISIONS_PER_TURN: Final = 5


class TurnStanding(StrEnum):
    """Where a turn that is ending stands with the stand-in's decisions."""

    #: This end may be judged.
    JUDGE = "judge"
    #: The agent did nothing since the last decision.
    DECLINED = "declined"
    #: The turn had ``MAX_DECISIONS_PER_TURN`` decisions already.
    TURN_LIMIT = "turn_limit"
    #: Claude Code says a hook sent the turn back, and no decision is found to go with
    #: it: another hook did, or the entry has a shape this cannot read. Nothing can be
    #: counted then, so the turn ends: that is what keeps the hook from looping.
    OTHER_HOOK = "other_hook"


@dataclass(frozen=True)
class TurnDecisions:
    """The stand-in's decisions in one turn, oldest first."""

    texts: tuple[str, ...]
    #: Whether the agent has used a tool since the last of them. One that only talked
    #: has declined the decision, or asked again.
    worked_since: bool
    #: The case of the last of them, when the decision named one.
    case_id: int | None = None
    #: Whether a step that the hook gave began the turn.
    after_step: bool = False

    def standing(self, *, continuing: bool) -> TurnStanding:
        """Whether the stand-in may judge this end of the turn, or why it may not.

        ``continuing`` is Claude Code's word that a ``Stop`` hook already sent the
        agent back. It says so after a step too, which is no decision.
        """
        if not self.texts:
            unknown = continuing and not self.after_step
            return TurnStanding.OTHER_HOOK if unknown else TurnStanding.JUDGE
        if not self.worked_since:
            return TurnStanding.DECLINED
        if len(self.texts) >= MAX_DECISIONS_PER_TURN:
            return TurnStanding.TURN_LIMIT
        return TurnStanding.JUDGE


@dataclass(frozen=True)
class _Decision:
    text: str
    case_id: int | None


def _hooks_text(entry: dict[str, Any]) -> str:
    """The text of an entry that a hook's reason may be in; empty for any other."""
    if entry.get("type") != ENTRY_USER or entry.get("origin"):
        return ""
    content = _dict(entry.get("message")).get("content")
    return content if isinstance(content, str) else ""


def _is_step(entry: dict[str, Any]) -> bool:
    """Whether this entry gave the agent a step. The step may quote anything after its
    opening words, those of a decision too, and a decision may quote a step's."""
    before, step, _ = _hooks_text(entry).partition(STEP_PREFIX)
    return bool(step) and REASON_PREFIX not in before


def _decision(entry: dict[str, Any]) -> _Decision | None:
    """The stand-in's decision this entry gave the agent; ``None`` for any other."""
    content = _hooks_text(entry)
    if REASON_PREFIX not in content:
        return None
    given = content.partition(REASON_PREFIX)[2]
    text, _, after = given.partition(REASON_SUFFIX)
    return _Decision(text, case_named(after))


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
    decisions: list[_Decision] = []
    worked_since = after_step = False
    for entry in session_entries(newest_first):
        after_step = _is_step(entry)
        if after_step or _begins_turn(entry):
            break
        decision = _decision(entry)
        if decision is not None:
            decisions.append(decision)
        elif not decisions and _uses_tool(entry):
            worked_since = True
    return TurnDecisions(
        tuple(decision.text for decision in reversed(decisions)),
        worked_since,
        decisions[0].case_id if decisions else None,
        after_step,
    )


def was_given_a_step(newest_first: Iterable[str]) -> bool:
    """Whether the hook gave the session a step at any time."""
    return any(map(_is_step, session_entries(newest_first)))
