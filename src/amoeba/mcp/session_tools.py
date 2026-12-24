"""``report_state``: the one tool that is not an operation (slice 381, D7).

It speaks for the session this server serves, so it takes no ``directory`` and has no
CLI form. The step runs as a tick's does: what it needs of ``PresenceState`` is read on
the event loop, and a worker thread opens its own steps, runs the one step and closes
them. It is one attempt: a report that does not arrive is lost, and the agent carries
on with its work.
"""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum
from typing import Annotated, Final

import anyio
import anyio.to_thread
import mcp_types as types
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from amoeba import wiring
from amoeba.mcp.presence import PresenceState, ToolPresence
from amoeba.operations.reject_codes import validation_problems
from amoeba.wiring_presence import (
    LastReply,
    SessionIdentity,
    SessionReportOutcome,
    SessionReportRequest,
    SessionState,
    StepSource,
    clean_line,
    report_session,
)

REPORT_STATE: Final = "report_state"
#: The ``no_session`` reason before a first tick has finished.
NO_TICK_YET_REASON: Final = (
    "this session's first call to the hub has not finished; it is not listed yet"
)
#: The ``no_session`` reason when the member is known and the session's row is gone, as
#: after a sleep.
NO_LIVE_ROW_REASON: Final = "this session is not listed now; its next tick lists it"
_REJECTED: Final = "rejected"


class AgentState(StrEnum):
    """The states an agent reports: a finished turn is the hooks' to report."""

    WORKING = SessionState.WORKING.value
    WAITING = SessionState.WAITING.value


class ReportNotSent(Exception):
    """The hub or the store did not take the report; the message says to carry on."""


class ReportStateRequest(BaseModel):
    """What this session is doing now."""

    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)

    state: Annotated[
        AgentState,
        Field(
            description="`working` when you start a piece of work; `waiting` before "
            "you end a turn that hands something to the user."
        ),
    ]
    line: Annotated[
        str,
        Field(
            description="One line: the work, or what you need from the user. Longer "
            "than 200 characters is cut."
        ),
    ]

    @field_validator("line")
    @classmethod
    def _line_says_something(cls, value: str) -> str:
        line = clean_line(value)
        if line is None:
            raise ValueError("line must not be blank")
        return line


REPORT_STATE_TOOL: Final = types.Tool(
    name=REPORT_STATE,
    description=(
        "Say what this session is doing, for the user's list of sessions (`status`). "
        "`working` when you start a piece of work, with one line naming it; `waiting` "
        "before you end a turn that hands something to the user, with what you need "
        "from them. Do not call it at any other time. If it fails, carry on."
    ),
    input_schema=ReportStateRequest.model_json_schema(),
)


async def report_state(
    arguments: Mapping[str, object] | None, presence: ToolPresence
) -> dict[str, object]:
    """Record the report for this server's session and return the tool's JSON result.

    Raises:
        ReportNotSent: The hub or the store refused it or did not answer.
    """
    try:
        request = ReportStateRequest.model_validate(dict(arguments or {}))
    except ValidationError as error:
        return {"outcome": _REJECTED, "problems": list(validation_problems(error))}
    state = presence.state
    with anyio.move_on_after(presence.first_tick_wait_seconds):
        await state.resolved.wait()
    # Read on the loop: the worker thread is given the identity, never the state.
    identity = state.identity
    if state.member_id is None or identity is None:
        return _no_session(state, state.off_reason, NO_TICK_YET_REASON)
    try:
        outcome = await anyio.to_thread.run_sync(
            _send, presence.open_steps, identity, request, abandon_on_cancel=True
        )
    except wiring.OPERATIONAL_ERRORS as error:
        raise ReportNotSent(
            f"{type(error).__name__}: {error}; the report was not recorded, carry "
            "on with the work"
        ) from error
    if outcome is not SessionReportOutcome.RECORDED:
        return _no_session(state, None, NO_LIVE_ROW_REASON)
    return {"outcome": outcome.value}


def _no_session(
    state: PresenceState, reason: str | None, otherwise: str
) -> dict[str, object]:
    return {
        "outcome": SessionReportOutcome.NO_SESSION.value,
        "reason": reason or state.last_error or otherwise,
    }


def _send(
    open_steps: StepSource, identity: SessionIdentity, request: ReportStateRequest
) -> SessionReportOutcome:
    """The one step, in a worker thread that opens and closes its own steps. Giving the
    identity is what makes it one attempt (``wiring.session_step_source``)."""
    with open_steps(LastReply(), identity) as steps:
        return report_session(
            steps,
            SessionReportRequest(
                session_id=identity.session_id,
                client_process=None,
                state=SessionState(request.state.value),
                line=request.line,
                hook_order=None,
                here=None,
            ),
        )
