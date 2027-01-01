"""A ``claude`` for tests that uses the look-ups it is given, as the judge does.

It starts the server that ``--mcp-config`` names, asks the look-ups its script says,
prints each call and answer as Claude Code does, and ends with the script's verdict,
which cites them all. It is also the check of what that verdict orders and the rewrite
of it, and the two readings of the user's words about carrying on, which it knows by the
first line of the prompt and which have no look-ups. No
model is called. ``claude_stub`` has one that only prints.
"""

from __future__ import annotations

import json
import os
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Final, NoReturn

import anyio
import mcp_types as types
from claude_stub import answered_line, asked_line, printed, tools_line
from live_environment import process_environment
from mcp import ClientSession, StdioServerParameters, stdio_client
from operations.check_support import check_reply

from amoeba.look_ups.models import SOURCES_VARIABLE, LookUpHeader, tool_name
from amoeba.operations.mandate_words import GIVE_OPENING, READ_OPENING
from amoeba.operations.stand_in import CHILD_ENV_VAR
from amoeba.operations.stand_in_check import CHECK_OPENING
from amoeba.operations.stand_in_rewrite import REWRITE_OPENING

#: Longer than any time limit the config allows a judgement.
HANG_SECONDS: Final = 600
#: What it was last asked as the check, beside the program.
CHECK_PROMPT_FILE: Final = "check-prompt.txt"
#: The same for each reading of the user's words (slice 325).
GIVE_PROMPT_FILE: Final = "give-prompt.txt"
READ_PROMPT_FILE: Final = "read-prompt.txt"
#: What a server has of its caller's environment beside what every process has.
_GIVEN: Final = (SOURCES_VARIABLE, CHILD_ENV_VAR, "AMOEBA_HOME")

_PROGRAM: Final = """#!{python}
import sys
sys.path.insert(0, {tests!r})
from looking_claude import main
main({script!r})
"""


@dataclass(frozen=True)
class Script:
    """What the program does each time it runs."""

    #: Each look-up's name and arguments.
    asks: Sequence[tuple[str, Mapping[str, object]]] = ()
    #: The fields of its verdict, but for the numbers it cites; null when it fails.
    verdict: Mapping[str, object] | None = None
    #: Whether it goes on for ever after its look-ups.
    hangs: bool = False
    #: What it says as the check of that verdict; null when it fails.
    checks: str | None = field(default_factory=check_reply)
    #: Whether it goes on for ever as the check.
    check_hangs: bool = False
    #: The decision as it writes it out.
    rewrites: str = "Run the review of slice 9."
    #: What it reads the user's order to carry on as; null when it fails. A ``words``
    #: that is null is the last of the user's messages, whole.
    orders: Mapping[str, object] | None = None
    #: The same for what they wrote while a mandate goes.
    reads: Mapping[str, object] | None = None
    #: Whether it goes on for ever at that.
    reads_hangs: bool = False


def write_looking_claude(programs: Path, asked: Path, script: Script) -> Path:
    """Write it into ``programs``, to be put first on ``PATH``. Each run adds a line to
    ``asked``."""
    programs.mkdir(exist_ok=True)
    written = programs / "claude.json"
    written.write_text(json.dumps({**asdict(script), "asked": str(asked)}))
    program = programs / "claude"
    program.write_text(
        _PROGRAM.format(
            python=sys.executable, tests=str(Path(__file__).parent), script=str(written)
        ),
        encoding="utf-8",
    )
    program.chmod(0o755)
    return programs


def main(script: str) -> None:
    given = json.loads(Path(script).read_text(encoding="utf-8"))
    with Path(given["asked"]).open("a", encoding="utf-8") as asked:
        asked.write("asked\n")
    prompt = sys.stdin.read()
    if prompt.startswith(CHECK_OPENING):
        Path(script).with_name(CHECK_PROMPT_FILE).write_text(prompt, encoding="utf-8")
        _end(given["checks"], hangs=given["check_hangs"])
    if prompt.startswith(REWRITE_OPENING):
        _end(json.dumps({"text": given["rewrites"]}))
    if prompt.startswith(GIVE_OPENING):
        Path(script).with_name(GIVE_PROMPT_FILE).write_text(prompt, encoding="utf-8")
        _end(_with_words(given["orders"], prompt))
    if prompt.startswith(READ_OPENING):
        Path(script).with_name(READ_PROMPT_FILE).write_text(prompt, encoding="utf-8")
        _end(_with_words(given["reads"], prompt), hangs=given["reads_hangs"])
    config = json.loads(sys.argv[sys.argv.index("--mcp-config") + 1])
    [server] = config["mcpServers"].values()
    numbers = anyio.run(_look, server, given["asks"])
    verdict = given["verdict"]
    if verdict is not None:
        verdict = json.dumps({**verdict, "look_ups": numbers})
    _end(verdict, hangs=given["hangs"])


def _with_words(reply: dict[str, Any] | None, prompt: str) -> str | None:
    """``reply`` as JSON, each ``words`` that is null in it filled in."""
    if reply is None:
        return None
    text = prompt.rpartition("\nThe user:\n")[2].strip()
    parts: list[Any] = [reply, reply.get("order"), reply.get("extent")]
    for part in filter(None, parts):
        if "words" in part and part["words"] is None:
            part["words"] = text
    return json.dumps(reply)


def _end(says: str | None, *, hangs: bool = False) -> NoReturn:
    """Print the last line of a call and end; with nothing to say, as one that
    failed."""
    if hangs:
        time.sleep(HANG_SECONDS)
    if says is None:
        _print(printed(is_error=True, result="API Error: overloaded"))
        sys.exit(1)
    _print(printed(result=says))
    sys.exit()


async def _look(server: dict[str, Any], asks: list[tuple[str, Any]]) -> list[int]:
    """Make the look-ups, printing what comes; the numbers they got."""
    given = {name: os.environ[name] for name in _GIVEN if name in os.environ}
    parameters = StdioServerParameters(
        command=server["command"],
        args=server["args"],
        env=process_environment(os.environ, **given),
    )
    numbers: list[int] = []
    async with stdio_client(parameters) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            _print(tools_line([tool_name(tool.name) for tool in tools]))
            for count, (name, arguments) in enumerate(asks, start=1):
                call = f"call-{count}"
                _print(asked_line(call, tool_name(name), arguments))
                result = await session.call_tool(name, arguments)
                (block,) = result.content
                assert isinstance(block, types.TextContent)
                _print(answered_line(call, block.text))
                header = LookUpHeader.model_validate_json(block.text.split("\n")[0])
                numbers.append(header.look_up)
    return numbers


def _print(line: str) -> None:
    sys.stdout.write(f"{line}\n")
    sys.stdout.flush()
