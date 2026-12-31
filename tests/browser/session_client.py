"""A stand-in for an agent in a session: ``session_client.py SERVER NAME MODE``.

Run it in a checkout of a member. It starts ``SERVER`` (the ``amoeba-mcp`` to use)
there on the MCP SDK, reports that it waits with the line ``<NAME>: now or Friday?``,
and then reads ``inbox`` every two seconds until it is stopped. It prints each open
message of the user's once, as ``<NAME> got <id> <text>``; in mode ``answer`` it also
answers it, and in mode ``read`` it does not. It prints each notice of Amoeba's once, as
``<NAME> notice <id> <event>``.

With ``--say TEXT`` and ``--end MESSAGE`` it begins with a turn of its own, as a Claude
Code session does: the user's message TEXT, and the agent's closing MESSAGE, with the
options of ``stand_in_turn.py end``. It runs both hooks as its own children, so that
they find the same client as its ``amoeba-mcp`` does. With ``--end`` the hook reports
that it waits, with MESSAGE, and names the conversation; the line above is not reported.
Both need ``AMOEBA_HOME``.

SIGTERM and SIGINT end it: the call in hand finishes and the server's input is closed,
so ``amoeba-mcp`` makes its exit call, as when an agent's window is closed. A hook that
runs is killed, with all it started. A call that
fails is told on stderr and made again at the next turn.

The browser tests start it, and so do the walkthroughs of slices 386 and 324.
"""

from __future__ import annotations

import argparse
import os
import signal
import sys
import threading
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any, Final

import anyio
from mcp import ClientSession, StdioServerParameters, stdio_client

# Run as a script, it has its own directory on the path and not the tests'.
sys.path.append(str(Path(__file__).resolve().parents[1]))

import stand_in_turn
from turn_end_options import TurnEnd, add_end_options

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


@dataclass(frozen=True)
class FirstTurn:
    """The turn a session begins with, through the hooks."""

    name: str
    says: str | None
    ends: str | None
    how: TurnEnd
    #: Set when the script is asked to stop: the hook that runs is then killed.
    stopped: threading.Event = field(default_factory=threading.Event)

    def run(self) -> None:
        """Both hooks, one after the other; blocks until they have ended."""
        if self.says is None and self.ends is None:
            return
        session = stand_in_turn.Session.here(self.name)
        if self.says is not None:
            stand_in_turn.say(session, self.says, self.stopped)
        if self.ends is not None and not self.stopped.is_set():
            stand_in_turn.end(session, self.ends, self.how, self.stopped)


class Agent:
    """One session: what it has reported, and what it has seen in its inbox."""

    def __init__(
        self, session: ClientSession, name: str, mode: Mode, *, reported: bool
    ) -> None:
        self._session = session
        self._name = name
        self._mode = mode
        self._directory = str(Path.cwd())
        self._reported = reported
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
        notices: list[dict[str, Any]] = inbox["amoeba_notices"]
        for notice in notices:
            if notice["id"] not in self._seen:
                self._seen.add(notice["id"])
                print(
                    f"{self._name} notice {notice['id']} {notice['event']}", flush=True
                )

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


async def _serve(server: str, mode: Mode, first: FirstTurn) -> None:
    stopped = anyio.Event()

    async def wait_for_a_signal() -> None:
        with anyio.open_signal_receiver(*STOP_SIGNALS) as signals:
            async for _ in signals:
                stopped.set()
                first.stopped.set()
                return

    parameters = StdioServerParameters(command=server, env=dict(os.environ))
    async with anyio.create_task_group() as tasks:
        tasks.start_soon(wait_for_a_signal)
        async with stdio_client(parameters) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                # A thread, so that a signal is heard while a hook runs.
                await anyio.to_thread.run_sync(first.run)
                agent = Agent(
                    session, first.name, mode, reported=first.ends is not None
                )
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
    parser.add_argument("--say", metavar="TEXT", help="the user's message to it")
    parser.add_argument("--end", metavar="MESSAGE", help="what it ends its turn with")
    add_end_options(parser)
    given = parser.parse_args()
    first = FirstTurn(given.name, given.say, given.end, TurnEnd.of(given))
    anyio.run(_serve, given.server, Mode(given.mode), first)


if __name__ == "__main__":
    main()
