"""The one place that starts ``claude -p`` (slice 321, D7), against a stub of it."""

from __future__ import annotations

import json
import os
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path

import pytest
from claude_stub import (
    JUDGES_TOOLS,
    Rule,
    answered_line,
    asked_line,
    install_claude,
    judged,
    printed,
    tools_line,
)
from look_ups.support import repo_at, sources_of
from store.case_support import look_up

from amoeba.look_ups.models import LookUpSources, tool_name
from amoeba.operations.claude_call import NO_TOOLS, call_claude
from amoeba.operations.stand_in import CostLimitReached, StandInError

ALWAYS = [
    *("-p", "--model", "sonnet"),
    *("--strict-mcp-config", "--no-session-persistence"),
]
WITHOUT_LOOK_UPS = [
    *("--restricted", "--safe-mode", "--setting-sources", ""),
    *("--output-format", "json"),
]
WITH_LOOK_UPS = [
    *("--restricted", "--setting-sources", "", "--disable-slash-commands"),
    *("--allowedTools", "mcp__look_ups__*"),
    *("--output-format", "stream-json", "--verbose"),
]
SOURCES = sources_of(repo_at(Path("/work/amoeba")))
RECORDED = Path(__file__).parents[1] / "fixtures" / "claude"


def _call(
    cwd: Path,
    *,
    seconds: float = 30,
    tools: str = NO_TOOLS,
    max_cost_usd: float = 1,
    look_ups: LookUpSources | None = None,
    stopped: threading.Event | None = None,
) -> str:
    return call_claude(
        "What now?",
        "sonnet",
        seconds,
        cwd=cwd,
        tools=tools,
        max_cost_usd=max_cost_usd,
        look_ups=look_ups,
        stopped=stopped,
    )


@pytest.mark.parametrize(
    ("tools", "max_cost_usd"),
    [
        pytest.param("Read,Grep,Glob", 2, id="the label model"),
        pytest.param(NO_TOOLS, 1, id="the grader"),
    ],
)
def test_a_call_without_look_ups_has_none_of_their_arguments(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, tools: str, max_cost_usd: float
) -> None:
    stub = install_claude(tmp_path / "stub", monkeypatch, Rule(printed()))
    cwd = tmp_path / "work"
    cwd.mkdir()

    output = _call(cwd, tools=tools, max_cost_usd=max_cost_usd)

    assert output == printed()
    [call] = stub.calls
    # Sent for an empty value too, which turns every tool off.
    assert call.option("--tools") == tools
    limit = ["--tools", tools, "--max-budget-usd", f"{max_cost_usd}"]
    assert sorted(call.arguments) == sorted([*ALWAYS, *limit, *WITHOUT_LOOK_UPS])
    assert Path(call.directory) == cwd.resolve()
    assert (call.prompt, call.child, call.sources) == ("What now?", "1", None)


def test_the_judges_call_has_the_look_ups_server_and_no_other_tool(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stub = install_claude(tmp_path / "stub", monkeypatch, Rule(judged()))

    assert _call(tmp_path, max_cost_usd=0.5, look_ups=SOURCES) == judged()

    [call] = stub.calls
    config = call.option("--mcp-config")
    assert config is not None
    limit = ["--tools", "", "--max-budget-usd", "0.5", "--mcp-config", config]
    # ``--safe-mode`` would leave the server out.
    assert sorted(call.arguments) == sorted([*ALWAYS, *limit, *WITH_LOOK_UPS])
    server = {"command": sys.executable, "args": ["-m", "amoeba.look_ups"]}
    assert json.loads(config) == {"mcpServers": {"look_ups": server}}
    assert call.child == "1"
    assert call.sources is not None
    assert LookUpSources.model_validate_json(call.sources) == SOURCES


def test_a_call_that_fails_says_why_what_it_cost_and_what_was_looked_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    limit = judged(
        look_up(),
        is_error=True,
        result="You've hit your limit",
        total_cost_usd=0.4,
    )
    install_claude(tmp_path / "stub", monkeypatch, Rule(limit, exit_code=1))

    with pytest.raises(StandInError, match="exited 1: You've hit your limit") as raised:
        _call(tmp_path, look_ups=SOURCES)

    assert (raised.value.cost_usd, raised.value.look_ups) == (0.4, (look_up(),))


@pytest.mark.parametrize(
    ("limit", "shown"),
    [(0.5, "$0.50"), (1, "$1.00"), (0.001, "$0.001"), (0.125, "$0.125")],
)
def test_a_call_stopped_at_its_cost_names_the_limit_and_what_it_cost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, limit: float, shown: str
) -> None:
    # As recorded: the look-ups it had asked for were not answered.
    stopped = (RECORDED / "cost_limit.jsonl").read_text(encoding="utf-8")
    install_claude(tmp_path / "stub", monkeypatch, Rule(stopped, exit_code=1))

    with pytest.raises(CostLimitReached) as raised:
        _call(tmp_path, max_cost_usd=limit, look_ups=SOURCES)

    assert str(raised.value) == f"the model call reached its cost limit of {shown}"
    assert raised.value.cost_usd == 0.0056384
    assert [(one.number, one.known) for one in raised.value.look_ups] == [
        (1, False),
        (2, False),
    ]


def test_a_call_past_its_time_keeps_what_was_looked_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Killed with one look-up answered, one under way and a line half written, in the
    middle of a character."""
    under_way = asked_line("call-2", tool_name("published"), {"version": "0.9.0"})
    lines = [
        *judged(look_up()).splitlines()[:-1],
        under_way,
        answered_line("call-2", "half a l\xc3"),
    ]
    output = "\n".join(lines)
    cut = output[: output.index("\\u00c3")] + "\xc3"
    install_claude(tmp_path / "stub", monkeypatch, Rule(cut, linger=20))

    with pytest.raises(StandInError) as raised:
        _call(tmp_path, seconds=2, look_ups=SOURCES)

    assert str(raised.value) == "the model call gave no reply in 2 seconds"
    first, second = raised.value.look_ups
    assert first == look_up()
    assert (second.number, second.name, second.known) == (2, "published", False)
    assert second.seconds is None


@pytest.mark.parametrize(
    ("rule", "seconds"),
    [
        pytest.param(Rule("", exit_code=3, stderr="no such model"), 30, id="exits"),
        pytest.param(Rule(printed(), sleep=20), 0.5, id="hangs"),
        pytest.param(Rule("\xe9"), 30, id="is no UTF-8"),
    ],
)
def test_a_call_with_no_readable_end_failed_and_names_no_cost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rule: Rule, seconds: float
) -> None:
    install_claude(tmp_path / "stub", monkeypatch, rule)

    with pytest.raises(StandInError, match="the model call") as raised:
        _call(tmp_path, seconds=seconds)

    assert (raised.value.cost_usd, raised.value.look_ups) == (None, ())


def test_a_reply_that_is_no_utf_8_keeps_what_was_looked_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    output = f"{judged(look_up())}\n\xe9"
    install_claude(tmp_path / "stub", monkeypatch, Rule(output))

    with pytest.raises(StandInError, match="'utf-8' codec") as raised:
        _call(tmp_path, look_ups=SOURCES)

    assert raised.value.look_ups == (look_up(),)


def test_a_call_that_cannot_start_failed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))

    with pytest.raises(StandInError, match="the model call failed"):
        _call(tmp_path)


def test_the_stub_prints_the_tools_as_claude_code_does() -> None:
    recorded = (RECORDED / "look_ups.jsonl").read_text(encoding="utf-8")
    first = json.loads(recorded.splitlines()[0])

    assert sorted(first["tools"]) == sorted(JUDGES_TOOLS)
    ours = json.loads(tools_line(JUDGES_TOOLS))
    assert {key: first[key] for key in ("type", "subtype")} == {
        key: ours[key] for key in ("type", "subtype")
    }


# --- a call that can be stopped (slice 325) ------------------------------------------

#: Never replies, and has a child that would outlive it. It says who both are.
_WITH_A_CHILD = """#!/bin/sh
sleep 300 &
echo "$$ $!" > "$(dirname "$0")/started.part"
mv "$(dirname "$0")/started.part" "$(dirname "$0")/started"
wait
"""


def _is_there(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def _until(done: Callable[[], bool]) -> None:
    ends = time.monotonic() + 10
    while not done():
        assert time.monotonic() < ends
        time.sleep(0.02)


def test_a_call_that_is_stopped_ends_at_once_with_its_children(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    program = tmp_path / "claude"
    program.write_text(_WITH_A_CHILD)
    program.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
    stopped = threading.Event()
    failed: list[StandInError] = []

    def call() -> None:
        try:
            _call(tmp_path, stopped=stopped)
        except StandInError as error:
            failed.append(error)

    calling = threading.Thread(target=call)
    calling.start()
    started = tmp_path / "started"
    _until(started.exists)

    before = time.monotonic()
    stopped.set()
    calling.join(timeout=10)

    assert time.monotonic() - before < 1
    assert [str(error) for error in failed] == ["the model call was stopped"]
    pids = [int(pid) for pid in started.read_text().split()]
    _until(lambda: not any(map(_is_there, pids)))


def test_a_call_that_can_be_stopped_and_is_not_gives_what_any_does(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stub = install_claude(tmp_path / "stub", monkeypatch, Rule(printed(), sleep=0.5))

    assert _call(tmp_path, stopped=threading.Event()) == printed()

    [call] = stub.calls
    assert (call.prompt, call.child) == ("What now?", "1")


@pytest.mark.parametrize(
    ("rule", "seconds"),
    [
        pytest.param(Rule("", exit_code=3, stderr="no such model"), 30, id="exits"),
        pytest.param(Rule(judged(look_up()), linger=20), 2, id="hangs"),
        pytest.param(
            Rule(printed(is_error=True, result="hit your limit"), exit_code=1),
            30,
            id="fails",
        ),
        pytest.param(
            Rule((RECORDED / "cost_limit.jsonl").read_text("utf-8"), exit_code=1),
            30,
            id="reaches its cost",
        ),
        pytest.param(Rule("\xe9"), 30, id="is no UTF-8"),
    ],
)
def test_a_failure_is_the_same_with_an_event(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rule: Rule, seconds: float
) -> None:
    install_claude(tmp_path / "stub", monkeypatch, rule)
    raised: list[StandInError] = []
    for stopped in (None, threading.Event()):
        with pytest.raises(StandInError) as error:
            _call(tmp_path, seconds=seconds, stopped=stopped)
        raised.append(error.value)

    without, with_event = raised
    assert type(with_event) is type(without)
    assert str(with_event) == str(without)
    assert with_event.cost_usd == without.cost_usd
    assert with_event.look_ups == without.look_ups


def test_a_call_that_can_be_stopped_and_cannot_start_failed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))

    with pytest.raises(StandInError, match="the model call failed"):
        _call(tmp_path, stopped=threading.Event())
