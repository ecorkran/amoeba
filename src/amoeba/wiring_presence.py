"""The step and ``cf`` side of ``amoeba-mcp``'s session tick (slices 241, 263 D1, D3).

``amoeba.mcp`` reaches nothing but ``wiring`` and the operations' types (226 D10), so
the synchronous bodies its worker threads run live here: the caller gather, the two
session step calls and the machine's name. The tick never opens a store: the steps it
runs do (``wiring_door.steps_for``), in the thread that calls it. The types and errors
presence passes around are re-exported from here for the same reason.
"""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path

from amoeba.client.errors import (
    ClientFileError,
    HubCertificateError,
    HubRefusedError,
    HubUnreachableError,
)
from amoeba.config.home import AmoebaHomeError
from amoeba.config.user_config import ConfigError
from amoeba.operations.client_process import (
    ClientProcessMissing,
    PsRunner,
    find_client_process,
)
from amoeba.operations.deps import Deps
from amoeba.operations.errors import ContextForgeError
from amoeba.operations.here import gather_caller
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.steps.models_report import (
    SESSION_REPORT,
    SessionReportOutcome,
    SessionReportRequest,
    clean_line,
)
from amoeba.operations.steps.models_session import (
    SESSION_END,
    SESSION_TICK,
    SessionEndRequest,
    SessionTickReply,
    SessionTickRequest,
    TickEntry,
)
from amoeba.operations.store_steps import Steps, Way
from amoeba.program_version import program_version
from amoeba.store.errors import StoreBusyError, StoreError
from amoeba.store.vocabulary import DeliveryEvent, MessageKind, SessionState
from amoeba.upstream.context_forge.cli_call import CfRun
from amoeba.wire.protocol import SessionIdentity
from amoeba.wiring_door import joined
from amoeba.wiring_steps import (
    AFTER_STEP_ERRORS,
    LastReply,
    run_after_step,
)

__all__ = [
    "AFTER_STEP_ERRORS",
    "AmoebaHomeError",
    "CfRun",
    "ClientFileError",
    "ClientProcessMissing",
    "ConfigError",
    "ContextForgeError",
    "DeliveryEvent",
    "Deps",
    "HereCaller",
    "HereNotAProject",
    "HubCertificateError",
    "HubRefusedError",
    "HubUnreachableError",
    "LastReply",
    "MessageKind",
    "PsRunner",
    "SessionIdentity",
    "SessionReportOutcome",
    "SessionReportRequest",
    "SessionState",
    "SessionTickReply",
    "SessionTickRequest",
    "StepSource",
    "Steps",
    "StoreBusyError",
    "StoreError",
    "TickEntry",
    "Way",
    "clean_line",
    "end_session",
    "find_client_process",
    "gather_here",
    "machine_name",
    "program_version",
    "report_session",
    "run_after_step",
    "tick_session",
]

#: Opens the steps one worker thread uses and closes them when the thread is done: a
#: sqlite connection cannot cross threads, so a ``Steps`` never does either. Each
#: thread passes its own ``LastReply`` and the session's identity (the door sends it as
#: headers, D6).
type StepSource = Callable[
    [LastReply, SessionIdentity | None], AbstractContextManager[Steps]
]

#: The machine a session on the local way runs as.
LOCAL_MACHINE_NAME = "local"


def gather_here(directory: Path, cf_run: CfRun) -> HereCaller | HereNotAProject:
    """The directory's Context Forge project (D3); one ``cf`` call.

    Raises:
        ContextForgeError: ``cf`` failed or timed out.
    """
    return gather_caller(directory, cf_run)


def tick_session(steps: Steps, request: SessionTickRequest) -> SessionTickReply:
    """One ``session_tick`` step."""
    return steps.run(SESSION_TICK, request)


def end_session(steps: Steps, session_id: str) -> None:
    """One ``session_end`` step; an id with no row is done."""
    steps.run(SESSION_END, SessionEndRequest(session_id=session_id))


def report_session(steps: Steps, request: SessionReportRequest) -> SessionReportOutcome:
    """One ``session_report`` step."""
    return steps.run(SESSION_REPORT, request).outcome


def machine_name() -> str:
    """The client file's machine name, or ``local``.

    Raises:
        ClientFileError: The client file or the saved certificate does not load.
    """
    client_file = joined()
    return LOCAL_MACHINE_NAME if client_file is None else client_file.machine
