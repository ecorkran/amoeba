"""The look-ups' server over real stdio, with the SDK's client and no Claude Code."""

from __future__ import annotations

import json
import os
import sys
import time
from collections.abc import AsyncGenerator, Awaitable, Callable, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import anyio
import live_environment
import mcp_types as types
from mcp import ClientSession, StdioServerParameters, stdio_client

from amoeba.look_ups.models import SOURCES_VARIABLE, LookUpHeader, LookUpSources

SESSION_TIMEOUT_SECONDS: Final = 60.0
SERVER: Final = ("-m", "amoeba.look_ups")


@dataclass(frozen=True)
class Reply:
    """An answer as the judge reads it; ``header`` is null for one that has none."""

    header: LookUpHeader | None
    text: str
    is_error: bool

    @property
    def number(self) -> int | None:
        return self.header.look_up if self.header else None


@dataclass(frozen=True)
class Judge:
    """The other end of a server."""

    session: ClientSession
    instructions: str | None

    async def ask(self, name: str, **arguments: Any) -> Reply:
        result = await self.session.call_tool(name, arguments)
        (block,) = result.content
        assert isinstance(block, types.TextContent)
        first, _, rest = block.text.partition("\n")
        if not first.startswith("{"):
            return Reply(None, block.text, bool(result.is_error))
        header = LookUpHeader.model_validate_json(first)
        return Reply(header, rest, bool(result.is_error))


def environment_of(sources: LookUpSources | None, **extra: str) -> dict[str, str]:
    given = {SOURCES_VARIABLE: sources.model_dump_json()} if sources else {}
    return live_environment.process_environment(os.environ, **given, **extra)


@asynccontextmanager
async def judge_with(
    sources: LookUpSources,
    errors: Path,
    *,
    seconds: float = 600.0,
    server: tuple[str, ...] = SERVER,
) -> AsyncGenerator[Judge]:
    """A judge whose look-ups are ``sources``, none after ``seconds``. What the server
    writes on stderr goes to ``errors``."""
    until = time.time() + seconds
    parameters = StdioServerParameters(
        command=sys.executable,
        args=list(server),
        env=environment_of(sources.model_copy(update={"until": until})),
    )
    with errors.open("w", encoding="utf-8") as errlog:
        with anyio.fail_after(SESSION_TIMEOUT_SECONDS):
            async with stdio_client(parameters, errlog=errlog) as (read, write):
                async with ClientSession(read, write) as session:
                    begun = await session.initialize()
                    yield Judge(session, begun.instructions)


def judged[T](
    sources: LookUpSources,
    errors: Path,
    ask: Callable[[Judge], Awaitable[T]],
    **server: Any,
) -> T:
    """What ``ask`` gives with a server of its own."""

    async def run() -> T:
        async with judge_with(sources, errors, **server) as judge:
            return await ask(judge)

    return anyio.run(run)


def server_with(lines: str) -> tuple[str, ...]:
    """The server, started after ``lines`` of Python have changed a look-up."""
    return (
        "-c",
        "import dataclasses, sys, time\n"
        "from amoeba.look_ups import server, table\n"
        "from amoeba.look_ups.models import Found, LookUpName\n"
        f"{lines}\n"
        "server.main()\n",
    )


def request(number: int, method: str, params: Mapping[str, object]) -> bytes:
    """A request as it goes down the server's stdin."""
    message = {"jsonrpc": "2.0", "id": number, "method": method, "params": params}
    return json.dumps(message).encode() + b"\n"
