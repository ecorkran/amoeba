"""The work of a machine with no hub, done while ``amoeba view`` serves (383 D8).

With no hub, an answer is handed back and the runs are read again only by a session's
tick or by a command. If the page is all that is running, an answer given on it would
wait for ever, so the page's process runs the after-step every ``notify_poll_seconds``
as a session does: in one thread of its own, one at a time, each on a store it opens
and closes. What it starts is detached and leads its own session, so Ctrl-C at the
terminal stops the page and leaves a resumed run going.

No failure stops the thread or the page, and none is retried here: the next pass is the
retry. A run of the same expected failure is one line; an unexpected one is logged with
its traceback at every pass.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from types import TracebackType
from typing import Final, Self

from amoeba.config.home import AmoebaHomeError, StateLayout
from amoeba.config.user_config import ConfigError
from amoeba.failure_log import FailureLog
from amoeba.operations.deps import Deps
from amoeba.operations.local_store import open_state_store
from amoeba.operations.store_steps import LocalSteps
from amoeba.wiring import local_edges
from amoeba.wiring_steps import AFTER_STEP_ERRORS, LastReply, run_after_step

logger = logging.getLogger(__name__)

THREAD_NAME: Final = "amoeba-view-work"
#: What one pass raises when it cannot finish; the work is found again by the next.
PASS_ERRORS: Final = (*AFTER_STEP_ERRORS, ConfigError, AmoebaHomeError)


class LocalWork:
    """Runs the after-step every ``seconds`` until the ``with`` block ends."""

    def __init__(
        self, layout: StateLayout, deps: Callable[[], Deps], seconds: float
    ) -> None:
        self._layout = layout
        self._deps = deps
        self._seconds = seconds
        self._stopped = threading.Event()
        self._failures = FailureLog("after-step")
        # A daemon, so a second Ctrl-C while a slow pass is waited for still ends the
        # process.
        self._thread = threading.Thread(target=self._run, name=THREAD_NAME, daemon=True)

    def __enter__(self) -> Self:
        self._thread.start()
        return self

    def __exit__(
        self,
        _type: type[BaseException] | None,
        _error: BaseException | None,
        _traceback: TracebackType | None,
    ) -> None:
        """Start no other pass, and wait for one that is running: it may hold a claim
        whose child it has not started yet."""
        self._stopped.set()
        self._thread.join()

    def _run(self) -> None:
        while not self._stopped.is_set():
            self._pass()
            self._stopped.wait(self._seconds)

    def _pass(self) -> None:
        try:
            with open_state_store(self._layout) as store:
                steps = LocalSteps(store, local_edges())
                run_after_step(steps, self._deps, LastReply(), prunes=True)
            self._failures.recovered()
        except PASS_ERRORS as error:
            # Not re-raised: the page goes on, and the next pass is the retry.
            self._failures.failed(error)
        except Exception:
            # The thread's one boundary: log it and go on to the next pass.
            logger.exception("the after-step failed unexpectedly")
