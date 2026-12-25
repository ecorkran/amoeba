"""Documents and helpers for the ``session_report`` tests (slice 381)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from store.message_support import NOW
from user_configs import user_config

from amoeba.operations.steps.dispatch import StepEdges, run_step
from amoeba.operations.steps.models_report import (
    SessionReportOutcome,
    SessionReportReply,
)
from amoeba.store.models import SessionReport
from amoeba.store.session_reports import newest_reports
from amoeba.store.store import Store
from operations.message_support import RECIPIENT
from operations.session_steps_rig import SESSION_ID

#: The client process of a hook's report unless a test gives another.
CLIENT: int = 4242


def agent_report(
    state: str = "working",
    line: str | None = "Reading the plan",
    session_id: str = SESSION_ID,
) -> dict[str, Any]:
    """The document the tool sends."""
    return {
        "session_id": session_id,
        "client_process": None,
        "state": state,
        "line": line,
        "hook_order": None,
        "here": None,
    }


def hook_report(
    state: str = "working",
    line: str | None = None,
    *,
    order: int = 100,
    client_process: int = CLIENT,
    here: dict[str, str] | None = None,
    conversation: str | None = None,
) -> dict[str, Any]:
    """The document a hook's child sends."""
    return {
        "session_id": None,
        "client_process": client_process,
        "state": state,
        "line": line,
        "hook_order": order,
        "here": here if here is not None else {"project_id": RECIPIENT},
        "conversation": conversation,
    }


def report(
    store: Store, document: dict[str, Any], now: datetime = NOW
) -> SessionReportOutcome:
    reply = run_step(
        "session_report", store, document, StepEdges(lambda: now, user_config)
    )
    assert isinstance(reply, SessionReportReply)
    return reply.outcome


def newest(store: Store, session_id: str = SESSION_ID) -> SessionReport | None:
    with store.read() as transaction:
        return newest_reports(transaction, (session_id,)).get(session_id)


def shown(store: Store, session_id: str = SESSION_ID) -> tuple[str, str | None] | None:
    """The state and line of the session's newest report."""
    found = newest(store, session_id)
    return None if found is None else (found.state.value, found.line)
