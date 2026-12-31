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
import threading
import time
from collections.abc import Generator
from contextlib import contextmanager, suppress
from contextvars import ContextVar
from pathlib import Path
from typing import Final

from amoeba.look_ups.models import (
    MCP_SERVER_NAME,
    SOURCES_VARIABLE,
    LookUpSources,
    tool_name,
)
from amoeba.operations.processes import terminate_group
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
#: How often a call that can be stopped looks whether it was.
_STOP_CHECK_SECONDS: Final = 0.1
#: What a stopped call has printed is there at once; one of its children that left its
#: process group could hold the pipe open.
_LAST_OUTPUT_SECONDS: Final = 1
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
    stopped: threading.Event | None = None,
) -> str:
    """What Claude Code printed for one call to ``model`` in ``cwd``, given at most
    ``seconds`` and ``max_cost_usd``. ``tools`` are the names of its own tools that it
    may use, joined by commas. With ``look_ups`` it also has Amoeba's look-ups into
    those sources, and prints a line for each thing that happened. Half a character in
    ``prompt``, which a cut transcript may hold and no call can be sent, is sent as a
    question mark. Once ``stopped`` is set the call is ended with all that it started,
    and fails.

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
        given = prompt.encode("utf-8", errors="replace")
        environment = _environment(look_ups)
        if stopped is None:
            completed = subprocess.run(  # noqa: S603 - fixed argv, prompt on stdin
                argv,
                input=given,
                capture_output=True,
                cwd=cwd,
                env=environment,
                timeout=seconds,
                check=False,
                start_new_session=_apart.get(),
            )
        else:
            completed = _run_until(stopped, argv, given, cwd, environment, seconds)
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


def _run_until(  # noqa: PLR0913 - what ends it, and what a process is started with
    stopped: threading.Event,
    argv: list[str],
    given: bytes,
    cwd: Path,
    environment: dict[str, str],
    seconds: float,
) -> subprocess.CompletedProcess[bytes]:
    """The call in a session of its own, so that it can be ended with its children. When
    this process is killed it goes on by itself, as far as its cost limit.

    Raises:
        StandInError: ``stopped`` was set.
        subprocess.TimeoutExpired: ``seconds`` are over. It has what was printed.
        OSError: It could not start.
    """
    ends = time.monotonic() + seconds
    process = subprocess.Popen(  # noqa: S603 - fixed argv, prompt on stdin
        argv,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=cwd,
        env=environment,
        start_new_session=True,
    )
    try:
        # Asked again, ``communicate`` goes on where it was and takes no input twice.
        prompt: bytes | None = given
        while not stopped.is_set():
            left = ends - time.monotonic()
            if left <= 0:
                terminate_group(process)
                raise subprocess.TimeoutExpired(argv, seconds, _printed_by(process))
            try:
                out, err = process.communicate(prompt, min(left, _STOP_CHECK_SECONDS))
            except subprocess.TimeoutExpired:
                prompt = None  # it goes on: look again whether it is to end
            else:
                return subprocess.CompletedProcess(argv, process.returncode, out, err)
        raise StandInError("the model call was stopped")
    finally:
        # Also for a Ctrl-C, which does not reach a session of its own.
        if process.returncode is None:
            terminate_group(process)
        _close(process)


def _printed_by(process: subprocess.Popen[bytes]) -> bytes | None:
    """What an ended process had printed."""
    try:
        return process.communicate(timeout=_LAST_OUTPUT_SECONDS)[0]
    except subprocess.TimeoutExpired as error:
        return error.stdout  # a child of it holds the pipe; this is all there is


def _close(process: subprocess.Popen[bytes]) -> None:
    for pipe in (process.stdin, process.stdout, process.stderr):
        if pipe is not None:
            with suppress(BrokenPipeError):  # a prompt it did not read to its end
                pipe.close()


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
