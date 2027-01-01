"""What both doors share (slice 226, D4): config, store, deps and ``invoke``.

The CLI and the MCP server are two doors onto the same operations. This module
holds the one place that knows how each operation's arguments are placed (the
store, the config, the document, the directory, the deps and the clock), so a door
only parses its own input and prints or returns the result. It also re-exports the
types a door needs, so ``amoeba.mcp`` imports nothing from ``store``, ``config`` or
``upstream``.

Only ``cli``, ``mcp`` and this module may call ``state_layout()``, ``config_home()``
and ``state_home()``; the store is opened only through ``open_state_store``.
"""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager, ExitStack
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import Final, assert_never

from amoeba.client.errors import (
    ClientFileError,
    HubCertificateError,
    HubRefusedError,
    HubUnreachableError,
    JoinError,
    UploadSourceError,
)
from amoeba.config.home import (
    StateLayout,
    config_path,
    squadron_runs_dir,
    state_layout,
)
from amoeba.config.user_config import UserConfig, load_user_config
from amoeba.operations.answer import answer
from amoeba.operations.answering_run import STDERR_LOG_SUFFIX, STDOUT_LOG_SUFFIX
from amoeba.operations.deadline import check_within_deadline
from amoeba.operations.deps import Deps, production_deps
from amoeba.operations.errors import OPERATION_ERRORS, DeadlineError
from amoeba.operations.local_store import (
    open_state_store,
    refuse_joined_or_hub_home,
    refuse_old_store,
)
from amoeba.operations.names import Door, OperationName
from amoeba.operations.processes import start_child
from amoeba.operations.prune import prune
from amoeba.operations.prune_models import Prune, PruneReport
from amoeba.operations.resume import LOG_STAMP_FORMAT
from amoeba.operations.resume_timing import resume_bound_seconds
from amoeba.operations.steps.dispatch import StepEdges
from amoeba.operations.steps.models_runs import OpenRunsReply
from amoeba.operations.store_steps import LocalSteps, Steps
from amoeba.store.store import BUSY_TIMEOUT_SECONDS, Store
from amoeba.upstream.squadron.launch import LaunchError, LaunchLogs
from amoeba.wire.protocol import SessionIdentity
from amoeba.wire.times import DOOR_VERSION, TICK_TIMES, DoorTimes
from amoeba.wiring_carry import place_carry_on
from amoeba.wiring_door import (
    joined,
    route,
    steps_for,
)
from amoeba.wiring_gather import place_served
from amoeba.wiring_presence import StepSource
from amoeba.wiring_results import OperationResult, is_rejected, result_document
from amoeba.wiring_steps import (
    DoorSteps,
    LastReply,
    StepReplyError,
    after_operation,
)

__all__ = [
    "OPERATIONAL_ERRORS",
    "DeadlineError",
    "Door",
    "LaunchError",
    "LaunchLogs",
    "OperationDeps",
    "OperationName",
    "OperationResult",
    "Store",
    "UserConfig",
    "answer_bound_seconds",
    "check_deadline",
    "check_local_home",
    "default_deps",
    "detached_logs",
    "invoke",
    "joined",
    "is_rejected",
    "load_config",
    "open_store",
    "session_step_source",
    "state_layout",
    "result_document",
    "start_child",
]

#: The bundle of injectable edges the operations take (``operations.deps.Deps``).
OperationDeps = Deps

#: The failures a door reports as ``<ExceptionName>: <message>`` and an exit-3 or
#: ``isError`` answer: config, home, Context Forge, Squadron and store failures.
OPERATIONAL_ERRORS: Final = (
    *OPERATION_ERRORS,
    JoinError,
    ClientFileError,
    HubUnreachableError,
    HubCertificateError,
    HubRefusedError,
    UploadSourceError,
    StepReplyError,
)


def load_config() -> UserConfig:
    """The user config from the config home.

    Raises:
        ConfigError: The file is missing or has a bad or unknown key.
        AmoebaHomeError: ``AMOEBA_HOME`` is set but empty or relative.
    """
    return load_user_config(config_path())


def check_local_home() -> None:
    """Refuse a home that no local call could be served from, before any is (266 D2).
    It only looks.

    Raises:
        AmoebaHomeError: ``AMOEBA_HOME`` is set but empty or relative.
        LocalStoreClosedError: This machine is joined to a hub.
        HubHomeError: This home is a hub's.
        StoreError: The only store is a pre-228 one.
    """
    layout = state_layout()
    refuse_joined_or_hub_home(layout)
    refuse_old_store(layout)


def open_store(layout: StateLayout) -> Store:
    """The local store, through its only opener (``operations.local_store``)."""
    return open_state_store(layout)


def _prune_in(layout: StateLayout) -> Prune:
    """``prune`` with the layout bound, so the operations never see the environment."""

    def prune_layout(
        open_runs: Callable[[], OpenRunsReply], *, now: datetime
    ) -> PruneReport:
        return prune(open_runs, layout, now)

    return prune_layout


def default_deps(layout: StateLayout) -> Deps:
    """The real edges, with the layout's directories.

    Raises:
        AmoebaHomeError: Squadron's run directory cannot be located.
    """
    return production_deps(
        answering_dir=layout.answering_dir,
        logs_dir=layout.logs_dir,
        calls_log_dir=layout.calls_log_dir,
        squadron_runs_dir=squadron_runs_dir(),
        prune=_prune_in(layout),
    )


def invoke(
    name: OperationName,
    document: object,
    directory: Path | None,
    door: Door,
    *,
    after_step: bool = True,
    door_times: DoorTimes = DoorTimes(),  # noqa: B008  frozen, no state to share
    session_id: str | None = None,
) -> OperationResult:
    """Run the in-process operation ``name`` on ``document`` and return its result.

    Opens the store, places the arguments exactly as the CLI
    always has, and closes the store whether the operation returns or raises.
    ``directory`` is the caller's checkout: required by ``add``, ``rm``, ``list``,
    ``status``, ``report_release``, ``changes``, ``carry_on``, the four message
    operations and ``said`` with neither a number nor a session, ignored by the
    others. ``door`` is the interface that carried the call, and ``session_id`` the
    session that made it when an MCP server did (386 D3).

    Raises:
        ValueError: ``name`` is ``handle_pause`` (the CLI's own body), or a
            directory-taking operation got none.
        OPERATIONAL_ERRORS: As the operation raises them.
    """
    if name is OperationName.HANDLE_PAUSE:
        raise _not_in_process(name)
    last = LastReply()
    layout = state_layout()
    deps = partial(default_deps, layout)
    # A joined machine's steps are the door's; the store, when opened, closes only
    # after the after-step ran.
    door_steps = DoorSteps(last)
    steps: Steps | None = door_steps
    with ExitStack() as stack:
        try:
            if name is OperationName.CARRY_ON:
                # It runs here and calls the steps itself, on a joined machine too.
                steps = None
                steps = stack.enter_context(
                    steps_for(layout, last, load_config, door_times)
                )
                return place_carry_on(steps, document, directory, door, deps())
            served = route(
                name,
                document,
                directory,
                door,
                deps,
                door_steps,
                door_times,
                session_id=session_id,
            )
            if served is not None:
                return served
            # Not joined: there are no steps until the store opens, and a store that
            # fails to open gets no after-step.
            steps = None
            store = stack.enter_context(open_store(layout))
            steps = LocalSteps(store, local_edges())
            return _dispatch(
                name, document, directory, door, store, layout, session_id=session_id
            )
        finally:
            # After the operation's own transactions closed, on both paths and every
            # path, a raise included, as in ``handle_pause``; never raises (262 D10).
            if after_step:
                after_operation(name, steps, last, deps)


def session_step_source(layout: StateLayout) -> StepSource:
    """The steps a serving session's worker threads open, each in its own thread: the
    door when this machine is joined, otherwise the local store (263 D1)."""

    def source(
        last: LastReply, identity: SessionIdentity | None
    ) -> AbstractContextManager[Steps]:
        # A session's own calls (with an identity) are one attempt: the next tick is
        # the retry (D4). The after-step's writing calls keep the default retry.
        times = DoorTimes() if identity is None else TICK_TIMES
        return steps_for(layout, last, load_config, times, identity)

    return source


def local_edges() -> StepEdges:
    """The local steps' edges: the system clock and the user's config, loaded only by a
    step that needs it."""
    return StepEdges(lambda: datetime.now(UTC), load_config)


def _not_in_process(name: OperationName) -> ValueError:
    return ValueError(f"{name.value} is not run in-process: it is the CLI's own body")


def _dispatch(  # noqa: PLR0913 - invoke's arguments and the store it opened
    name: OperationName,
    document: object,
    directory: Path | None,
    door: Door,
    store: Store,
    layout: StateLayout,
    *,
    session_id: str | None = None,
) -> OperationResult:
    """``invoke``'s body: the operation ``name`` on ``document``."""
    match name:
        case OperationName.ANSWER:
            return answer(
                store,
                load_config(),
                document,
                deps=default_deps(layout),
                via=door,
                door_version=DOOR_VERSION,
            )
        case (
            OperationName.ADD
            | OperationName.RM
            | OperationName.LIST
            | OperationName.STATUS
            | OperationName.DECISIONS
            | OperationName.MARK_READ
            | OperationName.DISMISS
            | OperationName.RETRACT
            | OperationName.STANDING
            | OperationName.WITHDRAW
            | OperationName.REPORT_RELEASE
            | OperationName.CHANGES
            | OperationName.SEND
            | OperationName.INBOX
            | OperationName.REPLY
            | OperationName.CANCEL
            | OperationName.SAID
            | OperationName.SESSION
            | OperationName.NEEDS_YOU
            | OperationName.ACTIVITY
            | OperationName.CARRY_STOP
        ):
            # The client part (a ``cf`` failure raises before any store work), then
            # the hub part in process, as ``run_served`` runs it on the hub too.
            return place_served(
                name,
                store,
                document,
                directory,
                door,
                default_deps(layout),
                load_config,
                session_id=session_id,
            )
        case OperationName.HANDLE_PAUSE:
            raise AssertionError("invoke refused handle_pause before the dispatch")
        case OperationName.CARRY_ON:
            raise AssertionError("invoke placed carry_on before the dispatch")
        case _:
            assert_never(name)


#: Under the logs directory: the logs of operations the MCP server starts detached
#: (226 D6). Old files here are removed by ``prune`` like any other log.
MCP_LOG_DIRECTORY: Final = "mcp"


def detached_logs(
    operation: OperationName, started: datetime, unique: str
) -> LaunchLogs:
    """The stdout and stderr log paths of a detached ``operation`` started at
    ``started``: ``logs/mcp/<operation>/<UTC stamp>-<unique>.{stdout,stderr}.log``.

    Raises:
        AmoebaHomeError: ``AMOEBA_HOME`` is set but empty or relative.
    """
    directory = state_layout().logs_dir / MCP_LOG_DIRECTORY / operation.value
    stem = f"{started.strftime(LOG_STAMP_FORMAT)}-{unique}"
    return LaunchLogs(
        stdout=directory / f"{stem}{STDOUT_LOG_SUFFIX}",
        stderr=directory / f"{stem}{STDERR_LOG_SUFFIX}",
    )


#: Store waits ``answer`` can make before its resume: the store open, the opener's own
#: write (it makes the machine ``local`` and names members) and the answer's write
#: transaction, each at most one busy timeout.
ANSWER_STORE_WAITS: Final = 3


def answer_bound_seconds(config: UserConfig) -> float:
    """The longest an ``answer`` call can take (226 D12).

    ``resume_bound_seconds`` (the resume's wait, polls, terminate graces and store
    write) plus the store waits before it. ``answer`` calls no ``cf`` and no other
    ``sq`` command; the polls it makes are inside the resume bound.
    """
    return resume_bound_seconds(config) + ANSWER_STORE_WAITS * BUSY_TIMEOUT_SECONDS


def check_deadline(config: UserConfig, deadline_seconds: float) -> None:
    """Refuse a config whose ``answer`` could outlive the MCP call deadline.

    A call cut off after it recorded an answer and started a resume would report a
    timeout for work that happened, so the bound must be below the deadline.

    Raises:
        DeadlineError: ``answer_bound_seconds`` is not below ``deadline_seconds``;
            the message names ``resume_wait_seconds`` and the largest value allowed.
    """
    check_within_deadline(config, answer_bound_seconds(config), deadline_seconds)
