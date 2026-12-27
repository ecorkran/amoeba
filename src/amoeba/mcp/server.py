"""``amoeba-mcp``: the CLI's operations as MCP tools over stdio (slice 226, D1, D7).

A low-level server, so the published schema is each operation's own request model
and the raw arguments reach the operation unvalidated (the operations validate their
own input, so both doors give the same ``rejected`` result). Nothing here holds
operation logic: ``call_tool`` looks the tool up, runs it through ``in_process`` or
``detached``, and maps the outcome to a result or an ``isError`` text. Nothing prints
to stdout; logging goes to stderr.
"""

from __future__ import annotations

import json
import logging
import sys
from collections.abc import Mapping
from functools import partial
from typing import Any, Final, NoReturn

import anyio
import anyio.to_thread
import mcp_types as types
from mcp.server import Server, ServerRequestContext
from mcp.server.connection import Connection
from mcp.server.stdio import stdio_server

from amoeba import wiring
from amoeba.mcp.detached import (
    AmoebaScriptMissing,
    HandlePauseNotStarted,
    resolve_amoeba_script,
    start_handle_pause,
)
from amoeba.mcp.in_process import (
    CallTimedOut,
    run_in_process,
)
from amoeba.mcp.inbox_resource import initialization_options, register_inbox_resource
from amoeba.mcp.instructions import INSTRUCTIONS
from amoeba.mcp.pinned_loop import serve_pinned
from amoeba.mcp.presence import PresenceDeps, PresenceState, ToolPresence
from amoeba.mcp.presence_task import run_presence
from amoeba.mcp.session_tools import (
    REPORT_STATE,
    REPORT_STATE_TOOL,
    ReportNotSent,
    report_state,
)
from amoeba.mcp.tools import (
    TOOLS,
    RequestError,
    RunMode,
    ToolSpec,
    input_schema,
    prepare_arguments,
)
from amoeba.operations.errors import stderr_text
from amoeba.wire.times import MCP_CALL_DEADLINE_SECONDS

logger = logging.getLogger(__name__)

SERVER_NAME: Final = "amoeba"
#: Exit status of ``amoeba-mcp`` when it refuses to start.
EXIT_START_FAILED: Final = 1
#: The tools told which session is calling (386 D3): the user's messages are to one.
_TOLD_THE_SESSION: Final = frozenset(
    {wiring.OperationName.INBOX, wiring.OperationName.REPLY}
)
#: Failures reported as ``<ExceptionName>: <message>``: the operational errors, an
#: ``answer`` refused for a config the deadline cannot cover, and the two ways a
#: detached start fails.
_REPORTED_ERRORS: Final = (
    *wiring.OPERATIONAL_ERRORS,
    wiring.DeadlineError,
    AmoebaScriptMissing,
    HandlePauseNotStarted,
)


def _ok(document: dict[str, object]) -> types.CallToolResult:
    """A result: the JSON as ``structuredContent`` and as one text block."""
    return types.CallToolResult(
        content=[types.TextContent(type="text", text=json.dumps(document))],
        structured_content=document,
        is_error=False,
    )


def _error(text: str) -> types.CallToolResult:
    return types.CallToolResult(
        content=[types.TextContent(type="text", text=text)], is_error=True
    )


def _spec_named(name: str) -> ToolSpec | None:
    return next((tool for tool in TOOLS if tool.name.value == name), None)


async def _run(
    spec: ToolSpec, arguments: Mapping[str, object] | None, session_id: str
) -> dict[str, object]:
    """Run the tool and return its JSON result; the errors propagate to the caller.
    ``session_id`` is this server's own, and no argument can give another."""
    if spec.mode is RunMode.DETACHED:
        # ``HandlePauseCall`` is the one validator of the detached request, the
        # directory included.
        return (await start_handle_pause(arguments)).model_dump(mode="json")
    document, directory = prepare_arguments(spec, arguments)
    told = session_id if spec.name in _TOLD_THE_SESSION else None
    return await run_in_process(spec, document, directory, session_id=told)


async def call_tool(
    name: str, arguments: Mapping[str, object] | None, presence: ToolPresence
) -> types.CallToolResult:
    """Run the tool ``name``; every outcome is a result, never an exception.

    This is the process boundary: the expected failures become ``isError`` texts
    (D7), and anything else is logged and reported as an internal error while the
    server keeps serving. An ``inbox`` call that completes without error may confirm
    push (slice 241, D6).
    """
    logger.info("tool %s called", name)
    try:
        if name == REPORT_STATE:
            return _ok(await report_state(arguments, presence))
        spec = _spec_named(name)
        if spec is None:
            return _error(f"unknown tool: {name}")
        document = await _run(spec, arguments, presence.state.session_id)
        # Serialized in a thread: a long ``decisions`` listing is not loop-sized work.
        result = await anyio.to_thread.run_sync(_ok, document)
        if spec.name is wiring.OperationName.INBOX:
            presence.inbox_called()
        return result
    except RequestError as error:
        return _error(f"RequestError: {error}")
    except CallTimedOut as error:
        return _error(f"TimedOut: {error}")
    except ReportNotSent as error:
        return _error(str(error))
    except _REPORTED_ERRORS as error:
        return _error(f"{type(error).__name__}: {error}")
    except Exception as error:
        logger.exception("tool %s failed unexpectedly", name)
        return _error(f"internal error: {error}")


def published_tools() -> list[types.Tool]:
    """Every tool the server offers: one per ``TOOLS`` row, and ``report_state``."""
    return [
        types.Tool(
            name=spec.name.value,
            description=spec.description,
            input_schema=input_schema(spec),
        )
        for spec in TOOLS
    ] + [REPORT_STATE_TOOL]


def build_server(presence: ToolPresence) -> Server[Any]:
    """The MCP server: one tool per ``TOOLS`` row and ``report_state``, no input
    validation by the SDK, and the ``amoeba://inbox`` resource over ``presence``
    (slice 241, D5).

    The published tools, with their schemas, are built once here, not per request.
    """
    published = types.ListToolsResult(tools=published_tools())

    async def on_list_tools(
        ctx: ServerRequestContext[Any], params: types.PaginatedRequestParams | None
    ) -> types.ListToolsResult:
        return published

    async def on_call_tool(
        ctx: ServerRequestContext[Any], params: types.CallToolRequestParams
    ) -> types.CallToolResult:
        return await call_tool(params.name, params.arguments, presence)

    server: Server[Any] = Server(
        SERVER_NAME,
        instructions=INSTRUCTIONS,
        on_list_tools=on_list_tools,
        on_call_tool=on_call_tool,
    )
    register_inbox_resource(server, presence.state)
    return server


async def _serve(deps: PresenceDeps) -> None:
    """Serve tools, with presence beside the loop in its own task (slice 241, D1)."""
    state = PresenceState(started_at=deps.clock())
    server = build_server(ToolPresence(state, deps.clock, deps.open_steps))

    async def presence(connection: Connection) -> None:
        await run_presence(connection, state, deps)

    async with stdio_server() as streams, server.lifespan(server) as lifespan_state:
        await serve_pinned(
            server,
            streams,
            initialization_options(server),
            presence,
            lifespan_state=lifespan_state,
        )


def serve(deps: PresenceDeps) -> None:
    """Serve over stdio until the client closes its end."""
    anyio.run(_serve, deps)


def _presence_deps() -> PresenceDeps:
    """The real step source, ``cf`` runner and clock; the config is read by the steps
    that need it, never here."""
    layout = wiring.state_layout()
    deps = wiring.default_deps(layout)
    return PresenceDeps(
        open_steps=wiring.session_step_source(layout),
        cf_run=deps.cf_run,
        clock=deps.clock,
        after_deps=partial(wiring.default_deps, layout),
    )


def _refuse_to_start(error: Exception) -> NoReturn:
    sys.stderr.write(f"error: {stderr_text(error)}\n")
    raise SystemExit(EXIT_START_FAILED)


def main() -> None:
    """Check the install, then the home and the config, then serve.

    Each failure to start is one stderr line, which the client shows, and a non-zero
    exit: a missing ``amoeba`` script, a client file or saved certificate that does not
    load, a hub's home, state from before slice 228 with no store beside it, a config
    missing a key (the push timing keys included), or one whose
    ``resume_wait_seconds`` is too large for the call deadline. With a client file the
    start reads no local file and calls no hub: a hub that is down is a skipped tick.
    """
    logging.basicConfig(
        stream=sys.stderr,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    try:
        resolve_amoeba_script()
        # With a client file the hub is the store and the config: the client file and
        # the saved certificate must load, and nothing local is moved or read. The hub
        # checks an ``answer`` against the deadline on its own part (D8, D9).
        if wiring.joined() is None:
            wiring.check_local_home()
            wiring.check_deadline(wiring.load_config(), MCP_CALL_DEADLINE_SECONDS)
        deps = _presence_deps()
    except (AmoebaScriptMissing, wiring.DeadlineError, *wiring.OPERATIONAL_ERRORS) as e:
        _refuse_to_start(e)
    serve(deps)
