"""The closed vocabularies of a mandate: the user's instruction to carry on with an
initiative (slice 325). A leaf module; ``031_mandates.sql`` holds the same values as
``CHECK`` lists.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Final


class WorkOrder(StrEnum):
    """In which order the plan is worked through (D1)."""

    #: Each slice end to end.
    SLICES = "slices"
    #: Every design, then every task breakdown, then every build.
    PHASES = "phases"


class StepPhase(StrEnum):
    """What one step does for its slice, in the order of work."""

    DESIGN = "design"
    TASKS = "tasks"
    #: Includes the merge.
    BUILD = "build"


class MandateState(StrEnum):
    """Where a mandate stands."""

    STANDING = "standing"
    #: It waits for the user, or for what holds it to be over.
    HELD = "held"
    #: Final.
    ENDED = "ended"


class HoldReason(StrEnum):
    """Why a mandate is held (D7)."""

    #: A place where the user said to stop.
    STOP = "stop"
    #: They told it to stop, or changed something.
    HE_WROTE = "he_wrote"
    #: The design leaves decisions to them.
    OPEN_DECISIONS = "open_decisions"
    #: The review of the step does not clear.
    REVIEW_FAILED = "review_failed"
    #: A run of the initiative is paused, or has lost its process.
    RUN_PAUSED = "run_paused"
    #: The step's run ended, and the plan does not show the step done.
    NOT_MOVED = "not_moved"
    #: The session was given the step twice and did not start it.
    NOT_STARTED = "not_started"
    #: The mandate names something that the plan does not have.
    NOT_IN_PLAN = "not_in_plan"
    #: An entry of the plan has no number.
    UNNUMBERED = "unnumbered"
    #: The plan, the list of runs or what they wrote could not be read.
    UNREADABLE = "unreadable"
    #: The session that carries it is gone (D9).
    SESSION_ENDED = "session_ended"


#: The reasons that are about a run which may be paused.
ABOUT_A_RUN: Final = frozenset({HoldReason.REVIEW_FAILED, HoldReason.RUN_PAUSED})


class MandateEnd(StrEnum):
    """How a mandate ended."""

    #: No step is left within its extent.
    FINISHED = "finished"
    #: The user, or an agent for them, stopped it.
    WITHDRAWN = "withdrawn"
    #: Another was given for the same initiative.
    REPLACED = "replaced"
    #: ``closes_at`` passed.
    AGED = "aged"
    MEMBER_REMOVED = "member_removed"


class StepState(StrEnum):
    """Where a claimed step stands."""

    CLAIMED = "claimed"
    #: The plan shows it done.
    DONE = "done"
    #: Its run ended, or the user said to try it again, and the plan does not show it
    #: done.
    FAILED = "failed"
    #: Its mandate ended first; its run goes on by itself.
    LEFT = "left"


#: How often one step's command is given before the mandate is held (D5, row 8).
TIMES_GIVEN: Final = 2
