"""The MCP server that gives the judge its look-ups (slice 322, D1, D5).

Claude Code starts it over stdio for one judgement. What it may look at comes in one
variable of its environment; it writes nothing and holds nothing after it ends. It is
the judge's alone and is not ``amoeba-mcp``.
"""

from __future__ import annotations

import logging
import os
import signal
import sys
import time
import traceback
from collections.abc import Mapping, MutableMapping
from functools import partial
from types import FrameType
from typing import Any, Final, NoReturn

import anyio
import anyio.to_thread
import mcp_types as types
from mcp.server import Server, ServerRequestContext
from mcp.server.stdio import stdio_server
from pydantic import BaseModel, ValidationError

from amoeba.look_ups.answers import (
    Answer,
    not_taken,
    not_told,
    recorded_answer,
    written,
)
from amoeba.look_ups.models import (
    LOOK_UPS_MAX,
    MCP_SERVER_NAME,
    SOURCES_VARIABLE,
    LookUp,
    LookUpName,
    LookUpRepo,
    LookUpSources,
    NotKnown,
    NotValid,
)
from amoeba.look_ups.table import (
    LOOK_UP_TOOLS,
    REPO_ARGUMENT,
    LookUpTool,
    tool_schema,
)

#: What spans the look-ups; each one's own description says the rest.
INSTRUCTIONS: Final = (
    "These look-ups read and change nothing. Ask those that do not depend on each "
    f"other together. There are {LOOK_UPS_MAX} in all, and none in the last quarter "
    "of your time. An answer of UNKNOWN is not a no, and asking the same again does "
    "not help."
)
#: The answer when there are no look-ups left, or no time for one.
NO_MORE: Final = "no more look-ups; answer with what you have"
#: Exit status when it refuses to start.
EXIT_START_FAILED: Final = 1


class SourcesMissing(Exception):
    """The server was not told what it may look at; its text is safe to print."""


class LookUpsServer:
    """The look-ups of one judgement. All of it but the look-ups themselves runs on the
    event loop, so the numbers need no lock."""

    def __init__(self, sources: LookUpSources, until: float) -> None:
        self._sources = sources
        self._until = until
        self._asked = 0
        self._tools = types.ListToolsResult(
            tools=[
                types.Tool(
                    name=name.value,
                    description=tool.description,
                    input_schema=tool_schema(tool, sources),
                )
                for name, tool in LOOK_UP_TOOLS.items()
            ]
        )

    async def _list_tools(
        self,
        ctx: ServerRequestContext[Any],
        params: types.PaginatedRequestParams | None,
    ) -> types.ListToolsResult:
        return self._tools

    async def _call_tool(
        self, ctx: ServerRequestContext[Any], params: types.CallToolRequestParams
    ) -> types.CallToolResult:
        if params.name not in LOOK_UP_TOOLS:
            return _result(f"there is no look-up {params.name}", is_error=True)
        if self._asked >= LOOK_UPS_MAX or time.time() > self._until:
            return _result(NO_MORE)
        self._asked += 1
        number, name = self._asked, LookUpName(params.name)
        tool = LOOK_UP_TOOLS[name]
        answer = await self._answer(name, tool, params.arguments or {})
        return _result(written(number, tool, answer))

    async def _answer(
        self, name: LookUpName, tool: LookUpTool, given: Mapping[str, object]
    ) -> Answer:
        """The look-up's answer, whatever comes of it. This is the process boundary: a
        failure nobody expected is an answer too, and names no more than its type."""
        started = time.monotonic()
        try:
            repo, arguments = _taken(self._sources, tool, given)
            for look_up in self._sources.recorded:
                if self._is_the_same(look_up, name, repo, arguments):
                    return recorded_answer(look_up, time.monotonic() - started)
            look = partial(
                tool.function,
                self._sources,
                repo,
                **arguments.model_dump(exclude_none=True),
            )
            with anyio.move_on_after(tool.seconds):
                found = await anyio.to_thread.run_sync(look, abandon_on_cancel=True)
                seconds = time.monotonic() - started
                return Answer(found.text, seconds, found.fact, found.known, found.cut)
            return not_told(f"it took over {tool.seconds:g} seconds", tool.seconds)
        except NotValid as error:
            return not_taken(error.why, time.monotonic() - started)
        except NotKnown as error:
            return not_told(error.why, time.monotonic() - started)
        except Exception as error:  # noqa: BLE001 - said without its message
            kind = type(error).__name__
            place = traceback.extract_tb(error.__traceback__)[-1]
            sys.stderr.write(
                f"look-up {name} failed: {kind} at {place.filename}:{place.lineno}\n"
            )
            return not_told(f"the look-up failed ({kind})", time.monotonic() - started)

    def _is_the_same(
        self,
        look_up: LookUp,
        name: LookUpName,
        repo: LookUpRepo | None,
        arguments: BaseModel,
    ) -> bool:
        """Whether ``look_up`` asked for this and was answered."""
        if look_up.name is not name or look_up.seconds is None:
            return False
        try:
            then = _taken(self._sources, LOOK_UP_TOOLS[name], look_up.arguments)
        except NotValid:
            # Its arguments were wrong then, or are of a repo that is not here now.
            return False
        return then == (repo, arguments)

    async def serve(self) -> None:
        """Serve over stdio until the client closes its end."""
        server: Server[Any] = Server(
            MCP_SERVER_NAME,
            instructions=INSTRUCTIONS,
            on_list_tools=self._list_tools,
            on_call_tool=self._call_tool,
        )
        async with stdio_server() as (read_stream, write_stream):
            try:
                await server.run(
                    read_stream, write_stream, server.create_initialization_options()
                )
            finally:
                _end_at_once()


def _result(text: str, *, is_error: bool = False) -> types.CallToolResult:
    return types.CallToolResult(
        content=[types.TextContent(type="text", text=text)], is_error=is_error
    )


def _taken(
    sources: LookUpSources, tool: LookUpTool, given: Mapping[str, object]
) -> tuple[LookUpRepo | None, BaseModel]:
    """The repo and the arguments that were given.

    Raises:
        NotValid: One of them is wrong. The reason quotes no value.
    """
    arguments = {name: value for name, value in given.items() if value is not None}
    repo = sources.repos[0] if sources.repos else None
    if repo is not None and REPO_ARGUMENT in arguments:
        name = arguments.pop(REPO_ARGUMENT)
        repo = next((repo for repo in sources.repos if repo.name == name), None)
        if repo is None:
            names = ", ".join(repo.name for repo in sources.repos)
            raise NotValid(f"`{REPO_ARGUMENT}` is one of: {names}")
    try:
        return repo, tool.arguments.model_validate(arguments)
    except ValidationError as error:
        wrong = "; ".join(
            f"`{'.'.join(str(part) for part in one['loc'])}`: {one['msg']}"
            for one in error.errors(include_input=False, include_url=False)
        )
        raise NotValid(wrong) from None


def _end_at_once() -> NoReturn:
    """End this process and each program it started. A look-up under way is in a thread
    that nothing can stop, so the process would otherwise wait for it."""
    if os.getpgrp() == os.getpid():
        os.killpg(0, signal.SIGKILL)
    os._exit(0)


def _on_signal(number: int, frame: FrameType | None) -> None:
    _end_at_once()


def _sources_from(environment: MutableMapping[str, str]) -> LookUpSources:
    """What may be looked at. Taken out of the environment, so that no program a
    look-up starts is given it.

    Raises:
        SourcesMissing: It is not there or cannot be read.
    """
    text = environment.pop(SOURCES_VARIABLE, None)
    if text is None:
        raise SourcesMissing(f"{SOURCES_VARIABLE} is not set")
    try:
        return LookUpSources.model_validate_json(text)
    except ValidationError as error:
        first = error.errors(include_input=False, include_url=False)[0]
        where = ".".join(str(part) for part in first["loc"])
        raise SourcesMissing(
            f"{SOURCES_VARIABLE} cannot be read: {where}: {first['msg']}"
        ) from None


def main() -> None:
    """Read the sources, then serve until the client closes its end."""
    try:
        sources = _sources_from(os.environ)
        if sources.until is None:
            raise SourcesMissing(f"{SOURCES_VARIABLE} has no `until`")
    except SourcesMissing as error:
        sys.stderr.write(f"error: {error}\n")
        raise SystemExit(EXIT_START_FAILED) from None
    # A log line could hold what a look-up read, and nobody reads this server's log.
    logging.disable()
    if os.getpgrp() != os.getpid():
        os.setsid()
    for ending in (signal.SIGTERM, signal.SIGINT):
        signal.signal(ending, _on_signal)
    anyio.run(LookUpsServer(sources, sources.until).serve)
