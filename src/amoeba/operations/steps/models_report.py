"""``session_report``'s models (381, D1).

A report comes from the session's agent, which gives its session id, or from a hook of
its client, which gives the client process, its place in the order of the hooks and the
checkout it ran in. The hub stamps the time and takes the machine from the caller.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Final, Self

from pydantic import ConfigDict, Field, StrictInt, field_validator, model_validator

from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.said_models import is_entry_id
from amoeba.operations.steps.model_base import Step, StepModel
from amoeba.operations.steps.models_session import PROCESS_ID_MAX
from amoeba.store.vocabulary import SessionState
from amoeba.wire.protocol import is_session_id

#: A report's line is cut to this, the mark that says so included.
REPORT_LINE_MAX_CHARS: Final = 200
CUT_MARK: Final = "…"
#: The largest integer SQLite holds.
_MAX_HOOK_ORDER: Final = 2**63 - 1


def clean_line(text: str) -> str | None:
    """``text`` as a report keeps it: one line of printable characters, cut to
    ``REPORT_LINE_MAX_CHARS``; ``None`` when nothing is left. The hook applies it
    before it passes a line on, and the step to every line it is given."""
    kept = "".join(char for char in text if char.isprintable() or char.isspace())
    line = " ".join(kept.split())
    if len(line) > REPORT_LINE_MAX_CHARS:
        line = line[: REPORT_LINE_MAX_CHARS - len(CUT_MARK)] + CUT_MARK
    return line or None


class SessionReportRequest(StepModel):
    """One report. A refused document's error quotes no input, the line included."""

    model_config = ConfigDict(hide_input_in_errors=True)

    #: Whose report it is, exactly one: the agent's own session id, or the process id
    #: of the client that ran the hook.
    session_id: str | None
    client_process: Annotated[StrictInt, Field(ge=1, le=PROCESS_ID_MAX)] | None
    state: SessionState
    line: str | None
    #: The machine's monotonic clock when the hook started; ``None`` from the agent.
    hook_order: Annotated[StrictInt, Field(ge=0, le=_MAX_HOOK_ORDER)] | None
    #: The project of the hook's directory; ``None`` from the agent.
    here: HereCaller | HereNotAProject | None
    #: Claude Code's id of the conversation the hook ran in, as ``said_record`` holds
    #: it (382 D1); ``None`` from the agent, whose server does not know it.
    conversation: str | None = None

    @field_validator("session_id")
    @classmethod
    def _session_id_has_its_shape(cls, value: str | None) -> str | None:
        if value is not None and not is_session_id(value):
            raise ValueError("session_id is not a session id")
        return value

    @field_validator("conversation")
    @classmethod
    def _conversation_has_its_shape(cls, value: str | None) -> str | None:
        if value is not None and not is_entry_id(value):
            raise ValueError("conversation is not a conversation id")
        return value

    @field_validator("line")
    @classmethod
    def _line_is_clean(cls, value: str | None) -> str | None:
        return None if value is None else clean_line(value)

    @model_validator(mode="after")
    def _from_an_agent_or_a_hook(self) -> Self:
        from_hook = self.client_process is not None
        if from_hook == (self.session_id is not None):
            raise ValueError("give session_id or client_process, exactly one")
        if from_hook != (self.hook_order is not None) or from_hook != (
            self.here is not None
        ):
            raise ValueError("hook_order and here go with client_process, both")
        return self


class SessionReportOutcome(StrEnum):
    RECORDED = "recorded"
    #: A later hook's report is there already, or the newest one says more.
    SUPERSEDED = "superseded"
    NO_SESSION = "no_session"
    #: No session, and the hook's checkout is no member's.
    NOT_MEMBER = "not_member"


class SessionReportReply(StepModel):
    outcome: SessionReportOutcome


#: A repeat adds a second, equal report, which changes nothing shown, so no result is
#: kept. The config gives the age at which a session stops being live.
SESSION_REPORT: Final = Step(
    "session_report",
    SessionReportRequest,
    SessionReportReply,
    writes=True,
    keeps_result=False,
    needs_config=True,
)
