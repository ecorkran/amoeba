"""The one place that starts ``claude -p`` (slice 321, D7), against a stub of it."""

from __future__ import annotations

from pathlib import Path

import pytest
from claude_stub import Rule, install_claude, printed

from amoeba.operations.claude_call import NO_TOOLS, call_claude
from amoeba.operations.stand_in import StandInError

ALWAYS = [
    "-p",
    "--model",
    "sonnet",
    "--strict-mcp-config",
    "--no-session-persistence",
    "--output-format",
    "json",
]
ISOLATED = ["--restricted", "--safe-mode", "--setting-sources", ""]


def _call(
    cwd: Path,
    *,
    seconds: float = 30,
    tools: str = NO_TOOLS,
    max_cost_usd: float | None = None,
    isolated: bool = False,
) -> str:
    return call_claude(
        "What now?",
        "sonnet",
        seconds,
        cwd=cwd,
        tools=tools,
        max_cost_usd=max_cost_usd,
        isolated=isolated,
    )


@pytest.mark.parametrize(
    ("tools", "max_cost_usd", "isolated", "more"),
    [
        pytest.param(NO_TOOLS, None, False, [], id="the hook"),
        pytest.param(NO_TOOLS, 1, False, ["--max-budget-usd", "1"], id="run's judge"),
        pytest.param(
            "Read,Grep,Glob",
            2,
            True,
            ["--max-budget-usd", "2", *ISOLATED],
            id="the label model",
        ),
        pytest.param(
            NO_TOOLS, 1, True, ["--max-budget-usd", "1", *ISOLATED], id="the grader"
        ),
    ],
)
def test_each_caller_gets_its_own_arguments(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    tools: str,
    max_cost_usd: float | None,
    isolated: bool,
    more: list[str],
) -> None:
    stub = install_claude(tmp_path / "stub", monkeypatch, Rule(printed()))
    cwd = tmp_path / "work"
    cwd.mkdir()

    output = _call(cwd, tools=tools, max_cost_usd=max_cost_usd, isolated=isolated)

    assert output == printed()
    [call] = stub.calls
    # Sent for an empty value too, which turns every tool off.
    assert call.option("--tools") == tools
    assert sorted(call.arguments) == sorted([*ALWAYS, "--tools", tools, *more])
    assert Path(call.directory) == cwd.resolve()
    assert (call.prompt, call.child) == ("What now?", "1")


def test_a_call_that_fails_says_why_and_what_it_cost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    limit = printed(is_error=True, result="You've hit your limit", total_cost_usd=0.4)
    install_claude(tmp_path / "stub", monkeypatch, Rule(limit, exit_code=1))

    with pytest.raises(StandInError, match="exited 1: You've hit your limit") as raised:
        _call(tmp_path)

    assert raised.value.cost_usd == 0.4


def test_a_call_stopped_at_its_cost_says_what_it_cost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stopped = printed("result", subtype="error_max_budget_usd", total_cost_usd=1.02)
    install_claude(tmp_path / "stub", monkeypatch, Rule(stopped, exit_code=1))

    with pytest.raises(StandInError) as raised:
        _call(tmp_path)

    assert raised.value.cost_usd == 1.02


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

    assert raised.value.cost_usd is None


def test_a_call_that_cannot_start_failed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))

    with pytest.raises(StandInError, match="the model call failed"):
        _call(tmp_path)
