"""A stand-in for an agent in a session: ``session_client.py SERVER NAME MODE``.

Run it in a checkout of a member. It starts ``SERVER`` (the ``amoeba-mcp`` to use)
there on the MCP SDK, reports that it waits with the line ``<NAME>: now or Friday?``,
and then reads ``inbox`` every two seconds until it is stopped. It prints each open
message of the user's once, as ``<NAME> got <id> <text>``; in mode ``answer`` it also
answers it, and in mode ``read`` it does not.

SIGTERM and SIGINT end it: the call in hand finishes and the server's input is closed,
so ``amoeba-mcp`` makes its exit call, as when an agent's window is closed. A call that
fails is told on stderr and made again at the next turn.

The browser tests start it, and so does the walkthrough of slice 386.
"""

from __future__ import annotations

import argparse
import os
import signal
import sys
from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path
from typing import Any, Final

import anyio
from mcp import ClientSession, StdioServerParameters, stdio_client

INBOX_SECONDS: Final = 2.0
ANSWER: Final = "Will do."
OPEN: Final = "open"
RECORDED: Final = "recorded"
STOP_SIGNALS: Final = (signal.SIGTERM, signal.SIGINT)


class Mode(StrEnum):
    #: Answers each message it reads.
    ANSWER = "answer"
    #: Reads each message and never answers.
    READ = "read"


class Agent:
    """One session: what it has reported, and which messages it has seen."""

    def __init__(self, session: ClientSession, name: str, mode: Mode) -> None:
        self._session = session
        self._name = name
        self._mode = mode
        self._directory = str(Path.cwd())
        self._reported = False
        self._seen: set[str] = set()

    async def turn(self) -> None:
        """Report once that it waits, then read the inbox and take what is new."""
        if not self._reported:
            line = f"{self._name}: now or Friday?"
            reply = await self._call("report_state", {"state": "waiting", "line": line})
            self._reported = reply is not None and reply["outcome"] == RECORDED
        inbox = await self._call("inbox", {"directory": self._directory})
        if inbox is None:
            return
        messages: list[dict[str, Any]] = inbox["user_messages"]
        for message in messages:
            if message["state"] == OPEN and message["id"] not in self._seen:
                await self._take(message)

    async def _take(self, message: Mapping[str, Any]) -> None:
        self._seen.add(message["id"])
        print(f"{self._name} got {message['id']} {message['text']}", flush=True)
        if self._mode is Mode.ANSWER:
            answer = {"id": message["id"], "action": "answer", "text": ANSWER}
            await self._call("reply", {"directory": self._directory, **answer})

    async def _call(
        self, tool: str, arguments: dict[str, object]
    ) -> dict[str, Any] | None:
        """The tool's result; ``None``, told on stderr, when it did not give one."""
        result = await self._session.call_tool(tool, arguments)
        document: dict[str, Any] | None = getattr(result, "structured_content", None)
        if document is None or document["outcome"] == "rejected":
            print(f"{self._name}: {tool} failed: {result}", file=sys.stderr, flush=True)
            return None
        return document


async def _serve(server: str, name: str, mode: Mode) -> None:
    stopped = anyio.Event()

    async def wait_for_a_signal() -> None:
        with anyio.open_signal_receiver(*STOP_SIGNALS) as signals:
            async for _ in signals:
                stopped.set()
                return

    parameters = StdioServerParameters(command=server, env=dict(os.environ))
    async with anyio.create_task_group() as tasks:
        tasks.start_soon(wait_for_a_signal)
        async with stdio_client(parameters) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                agent = Agent(session, name, mode)
                while not stopped.is_set():
                    await agent.turn()
                    with anyio.move_on_after(INBOX_SECONDS):
                        await stopped.wait()


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="session_client.py",
        description="Stand in for an agent in a session, in the current directory.",
    )
    parser.add_argument("server", metavar="SERVER", help="the amoeba-mcp to start")
    parser.add_argument("name", metavar="NAME", help="what it calls itself")
    parser.add_argument(
        "mode",
        metavar="MODE",
        choices=[mode.value for mode in Mode],
        help="answer: answer each message; read: only read them",
    )
    arguments = parser.parse_args()
    anyio.run(_serve, arguments.server, arguments.name, Mode(arguments.mode))


if __name__ == "__main__":
    main()
