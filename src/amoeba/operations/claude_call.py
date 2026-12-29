"""The one place that starts ``claude -p`` (slice 321, D7).

The hook's judge, the replay's label model and its grader all go through
``call_claude``, so what every call has in common is decided once: none of the user's
settings, no MCP server but the look-ups' own, no kept session, and the mark that keeps
the child's own hooks still.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import Final

from amoeba.look_ups.models import (
    MCP_SERVER_NAME,
    SOURCES_VARIABLE,
    LookUpSources,
    tool_name,
)
from amoeba.operations.stand_in import (
    CHILD_ENV_VAR,
    CostLimitReached,
    StandInError,
)
from amoeba.operations.stand_in_reply import (
    at_cost_limit,
    cost_in,
    failure_words,
    look_ups_in,
)

#: For a call that may use none of Claude Code's own tools: it reads an empty list as
#: none at all.
NO_TOOLS: Final = ""
#: Keeps the user's own settings, hooks, plugins and rules files out of a call, and
#: its file tools inside its directory (checked on 2.1.357, 2026-12-28).
_ISOLATED: Final = (
    *("--restricted", "--safe-mode", "--setting-sources", ""),
    *("--output-format", "json"),
)
#: The same for a call with look-ups, whose tools and answers are printed too.
#: ``--safe-mode`` would leave out their server.
_WITH_LOOK_UPS: Final = (
    *("--restricted", "--setting-sources", "", "--disable-slash-commands"),
    *("--allowedTools", tool_name("*")),
    *("--output-format", "stream-json", "--verbose"),
)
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
    max_cost_usd: float,
    look_ups: LookUpSources | None,
) -> str:
    """What Claude Code printed for one call to ``model`` in ``cwd``, given at most
    ``seconds`` and ``max_cost_usd``. ``tools`` are the names of its own tools that it
    may use, joined by commas. With ``look_ups`` it also has Amoeba's look-ups into
    those sources, and prints a line for each thing that happened. Half a character in
    ``prompt``, which a cut transcript may hold and no call can be sent, is sent as a
    question mark.

    Raises:
        CostLimitReached: The call was stopped at ``max_cost_usd``.
        StandInError: The call could not start, took too long, printed what is not
            UTF-8, or failed. It has the call's cost when Claude Code named one, and
            what had been looked up.
    """
    argv = [
        "claude",
        "-p",
        *("--model", model, "--tools", tools),
        "--strict-mcp-config",
        "--no-session-persistence",
        *("--max-budget-usd", f"{max_cost_usd}"),
        *(_ISOLATED if look_ups is None else ("--mcp-config", _server_config())),
        *(() if look_ups is None else _WITH_LOOK_UPS),
    ]
    try:
        completed = subprocess.run(  # noqa: S603 - fixed argv, prompt on stdin
            argv,
            input=prompt.encode("utf-8", errors="replace"),
            capture_output=True,
            cwd=cwd,
            env=_environment(look_ups),
            timeout=seconds,
            check=False,
            start_new_session=_apart.get(),
        )
    except subprocess.TimeoutExpired as error:
        why = f"the model call gave no reply in {round(seconds, 1):g} seconds"
        raise _failed(why, error.stdout) from error
    except OSError as error:
        raise StandInError(f"the model call failed: {error}") from error
    printed = _lenient(completed.stdout)
    if at_cost_limit(printed):
        raise CostLimitReached(
            f"the model call reached its cost limit of {_dollars(max_cost_usd)}",
            cost_in(printed),
            look_ups_in(printed),
        )
    if completed.returncode != 0:
        words = failure_words(printed, _lenient(completed.stderr))
        why = f"the model call exited {completed.returncode}: {words}"
        raise _failed(why, completed.stdout)
    try:
        return completed.stdout.decode("utf-8")
    except UnicodeDecodeError as error:
        raise _failed(f"the model call failed: {error}", completed.stdout) from error


def _server_config() -> str:
    """The look-ups' server, started with this process's own Python, so that both are
    of one version."""
    server = {"command": sys.executable, "args": ["-m", "amoeba.look_ups"]}
    return json.dumps({"mcpServers": {MCP_SERVER_NAME: server}})


def _environment(look_ups: LookUpSources | None) -> dict[str, str]:
    """The call's environment, which its MCP server has too."""
    environment = {**os.environ, CHILD_ENV_VAR: "1"}
    if look_ups is not None:
        environment[SOURCES_VARIABLE] = look_ups.model_dump_json()
    return environment


def _lenient(printed: bytes | None) -> str:
    """What a call printed: a kill can cut a character, or come before any."""
    return (printed or b"").decode("utf-8", errors="replace")


def _failed(why: str, printed: bytes | None) -> StandInError:
    """The error of a call that printed this much."""
    text = _lenient(printed)
    return StandInError(why, cost_in(text), look_ups_in(text))


def _dollars(limit: float) -> str:
    """The limit in cents, or whole when it is no number of cents."""
    cents = f"{limit:.2f}"
    return f"${cents}" if float(cents) == limit else f"${limit:g}"
