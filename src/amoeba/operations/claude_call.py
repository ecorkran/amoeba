"""The one place that starts ``claude -p`` (slice 321, D7).

The hook's judge, the replay's label model and its grader all go through
``call_claude``, so what every call has in common is decided once: no MCP server, no
kept session, the reply as one JSON object, and the mark that keeps the child's own
hooks still.
"""

from __future__ import annotations

import os
import subprocess
from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import Final

from amoeba.operations.stand_in import CHILD_ENV_VAR, StandInError
from amoeba.operations.stand_in_reply import cost_in, failure_words

#: For a call that may use no tool: Claude Code reads an empty list as none at all.
NO_TOOLS: Final = ""
#: Keeps the user's own settings, hooks, plugins and rules files out of a call, and
#: its file tools inside its directory (checked on 2.1.357, 2026-12-28).
_ISOLATED: Final = ("--restricted", "--safe-mode", "--setting-sources", "")
_apart: Final = ContextVar("_apart", default=False)


@contextmanager
def apart_from_the_terminal() -> Generator[None]:
    """Calls made in the block, by this thread, run in a session of their own, so a
    Ctrl-C at the terminal does not end them. They end by their limits. The hook does
    not use this: its call is to end with the hook."""
    token = _apart.set(True)
    try:
        yield
    finally:
        _apart.reset(token)


def call_claude(  # noqa: PLR0913 - what a call may differ in
    prompt: str,
    model: str,
    seconds: float,
    *,
    cwd: Path,
    tools: str,
    max_cost_usd: float | None,
    isolated: bool,
) -> str:
    """What Claude Code printed for one call to ``model`` in ``cwd``, given at most
    ``seconds`` and, unless it is ``None``, ``max_cost_usd``. ``tools`` are the names
    of those it may use, joined by commas. Half a character in ``prompt``, which a cut
    transcript may hold and no call can be sent, is sent as a question mark.

    Raises:
        StandInError: The call could not start, took too long, printed what is not
            UTF-8, or failed. It has the call's cost when Claude Code named one.
    """
    limit = () if max_cost_usd is None else ("--max-budget-usd", f"{max_cost_usd}")
    argv = [
        "claude",
        "-p",
        "--model",
        model,
        "--tools",
        tools,
        "--strict-mcp-config",
        "--no-session-persistence",
        "--output-format",
        "json",
        *limit,
        *(_ISOLATED if isolated else ()),
    ]
    sendable = prompt.encode("utf-8", errors="replace").decode("utf-8")
    try:
        completed = subprocess.run(  # noqa: S603 - fixed argv, prompt on stdin
            argv,
            input=sendable,
            capture_output=True,
            text=True,
            cwd=cwd,
            env={**os.environ, CHILD_ENV_VAR: "1"},
            timeout=seconds,
            check=False,
            start_new_session=_apart.get(),
        )
    except (OSError, subprocess.TimeoutExpired, UnicodeError) as error:
        # UnicodeError: a reply that is no UTF-8.
        raise StandInError(f"the model call failed: {error}") from error
    if completed.returncode != 0:
        why = failure_words(completed.stdout, completed.stderr)
        raise StandInError(
            f"the model call exited {completed.returncode}: {why}",
            cost_in(completed.stdout),
        )
    return completed.stdout
