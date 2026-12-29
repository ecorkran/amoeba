"""The look-ups over MCP, as Claude Code asks them (slice 322, D1, D2, D5)."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

import anyio
import pytest
from git_repo import commit_file, make_repo
from mcp_types.version import LATEST_HANDSHAKE_VERSION
from process_containment import contained_popen

from amoeba.look_ups.models import (
    LOOK_UPS_MAX,
    NO_MORE,
    SOURCES_VARIABLE,
    LookUpName,
    LookUpSources,
)
from amoeba.look_ups.server import INSTRUCTIONS
from look_ups.served import (
    SERVER,
    Judge,
    Reply,
    environment_of,
    judged,
    request,
    server_with,
)
from look_ups.support import Answer, put_on_path, repo_at, sources_of

#: How soon the server is gone once its input has closed.
GONE_SECONDS = 2.0
SECRET = "kumquat"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = make_repo(tmp_path / "repo")
    commit_file(root, "a.txt", "one\ntwo\n", "Add a")
    return root


@pytest.fixture
def errors(tmp_path: Path) -> Path:
    return tmp_path / "stderr"


# --- the tools --------------------------------------------------------------------


def test_the_tools_are_the_sixteen_look_ups(errors: Path) -> None:
    async def ask(judge: Judge) -> None:
        tools = (await judge.session.list_tools()).tools
        assert [tool.name for tool in tools] == [name.value for name in LookUpName]
        assert len(tools) == 16
        assert all(tool.description for tool in tools)
        for tool in tools:
            assert tool.input_schema["additionalProperties"] is False
            assert "repo" not in tool.input_schema["properties"]
        assert judge.instructions == INSTRUCTIONS

    judged(sources_of(), errors, ask)


def test_the_repo_is_chosen_from_the_sources_names(errors: Path) -> None:
    async def ask(judge: Judge) -> None:
        for tool in (await judge.session.list_tools()).tools:
            assert tool.input_schema["properties"]["repo"]["enum"] == ["one", "two"]
            assert "repo" not in tool.input_schema.get("required", [])

    judged(sources_of(repo_at(None, "one"), repo_at(None, "two")), errors, ask)


# --- how many, and until when -----------------------------------------------------


def test_the_twenty_first_look_up_is_refused(repo: Path, errors: Path) -> None:
    async def ask(judge: Judge) -> list[Reply]:
        return [
            await judge.ask("read_file", path="a.txt") for _ in range(LOOK_UPS_MAX + 1)
        ]

    *answered, refused = judged(sources_of(repo_at(repo)), errors, ask)

    assert [reply.number for reply in answered] == list(range(1, LOOK_UPS_MAX + 1))
    assert refused == Reply(None, NO_MORE, False)


def test_none_starts_when_the_time_for_them_is_over(repo: Path, errors: Path) -> None:
    refused = judged(
        sources_of(repo_at(repo)),
        errors,
        lambda judge: judge.ask("read_file", path="a.txt"),
        seconds=-1.0,
    )

    assert refused == Reply(None, NO_MORE, False)


def test_a_look_up_that_there_is_not_takes_no_number(repo: Path, errors: Path) -> None:
    async def ask(judge: Judge) -> tuple[Reply, Reply]:
        return await judge.ask("Bash"), await judge.ask("read_file", path="a.txt")

    wrong, right = judged(sources_of(repo_at(repo)), errors, ask)

    assert wrong == Reply(None, "there is no look-up Bash", True)
    assert right.number == 1


def test_two_asked_together_run_side_by_side(errors: Path) -> None:
    slow = server_with(
        "def slow(sources, repo):\n"
        "    time.sleep(1.5)\n"
        "    return Found('done', 'done')\n"
        "row = table.LOOK_UP_TOOLS[LookUpName.GIT_BRANCHES]\n"
        "table.LOOK_UP_TOOLS[LookUpName.GIT_BRANCHES] = "
        "dataclasses.replace(row, function=slow)"
    )

    async def ask(judge: Judge) -> tuple[list[Reply], float]:
        replies: list[Reply] = []

        async def one() -> None:
            replies.append(await judge.ask("git_branches"))

        started = time.monotonic()
        async with anyio.create_task_group() as both:
            both.start_soon(one)
            both.start_soon(one)
        return replies, time.monotonic() - started

    replies, seconds = judged(sources_of(), errors, ask, server=slow)

    assert sorted(reply.number or 0 for reply in replies) == [1, 2]
    assert seconds < 2.8


# --- start and end ----------------------------------------------------------------


@pytest.mark.parametrize(
    ("sources", "why"),
    [
        (None, f"{SOURCES_VARIABLE} is not set"),
        (sources_of(), f"{SOURCES_VARIABLE} has no `until`"),
    ],
)
def test_it_does_not_start_without_its_sources(
    sources: LookUpSources | None, why: str
) -> None:
    ended = subprocess.run(
        [sys.executable, *SERVER],
        env=environment_of(sources),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert ended.returncode == 1
    assert ended.stdout == ""
    assert ended.stderr == f"error: {why}\n"


def test_sources_that_cannot_be_read_are_not_quoted() -> None:
    environment = environment_of(None) | {SOURCES_VARIABLE: f'{{"pypi": ["{SECRET}"]}}'}

    ended = subprocess.run(
        [sys.executable, *SERVER],
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert ended.returncode == 1
    assert ended.stderr.startswith(f"error: {SOURCES_VARIABLE} cannot be read: ")
    assert len(ended.stderr.splitlines()) == 1
    assert SECRET not in ended.stderr


def _is_running(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


@pytest.mark.parametrize("ending", ["input closed", "SIGTERM"])
def test_it_ends_at_once_with_a_look_up_under_way(
    ending: str, repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git = put_on_path(monkeypatch, tmp_path, "git", Answer((), wait=60.0))
    sources = sources_of(repo_at(repo)).model_copy(update={"until": time.time() + 600})
    process = contained_popen(
        [sys.executable, *SERVER],
        env=environment_of(sources),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    assert process.stdin is not None and process.stdout is not None
    hello = {
        "protocolVersion": LATEST_HANDSHAKE_VERSION,
        "capabilities": {},
        "clientInfo": {"name": "test", "version": "0"},
    }
    process.stdin.write(request(1, "initialize", hello))
    process.stdin.flush()
    process.stdout.readline()
    process.stdin.write(
        b'{"jsonrpc": "2.0", "method": "notifications/initialized"}\n'
        + request(2, "tools/call", {"name": "git_branches", "arguments": {}})
    )
    process.stdin.flush()
    waited_until = time.monotonic() + 20
    while not git.calls and time.monotonic() < waited_until:
        time.sleep(0.05)
    (call,) = git.calls

    if ending == "SIGTERM":
        process.terminate()
    else:
        process.stdin.close()
    process.wait(timeout=GONE_SECONDS)

    program = call["pid"]
    assert isinstance(program, int)
    gone_by = time.monotonic() + GONE_SECONDS
    while _is_running(program) and time.monotonic() < gone_by:
        time.sleep(0.05)
    assert not _is_running(program)
    environment = call["env"]
    assert isinstance(environment, dict)
    assert SOURCES_VARIABLE not in environment
