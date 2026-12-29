"""The judge's one call to a model (slice 322, D1): what it is given, and what of its
output makes a judgement. Against a stub of Claude Code."""

from __future__ import annotations

import json
import time
from pathlib import Path

import pytest
from claude_stub import JUDGES_TOOLS, Rule, install_claude, judged
from look_ups.support import repo_at, sources_of
from store.case_support import look_up

from amoeba.look_ups.models import LookUpName, LookUpSources
from amoeba.look_ups.table import LOOK_UP_TOOLS
from amoeba.operations.stand_in import Judgement, StandInError, Verdict
from amoeba.operations.stand_in_judge import ask_model
from amoeba.operations.stand_in_reply import ModelReply

SOURCES = sources_of(repo_at(Path("/repo")))


def _ask(cwd: Path | None = None, sources: LookUpSources = SOURCES) -> ModelReply:
    return ask_model(
        "Shall I?", "sonnet", 40, sources=sources, max_cost_usd=0.5, cwd=cwd
    )


def test_a_reply_has_everything_that_was_looked_up(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    said = {"verdict": "settled", "text": "Go on.", "look_ups": ["#1", 1]}
    look_ups = (look_up(1), look_up(2, known=False))
    output = judged(*look_ups, result=json.dumps(said))
    install_claude(tmp_path / "stub", monkeypatch, Rule(output))

    reply = _ask()

    assert reply.look_ups == look_ups
    assert reply.judgement == Judgement(Verdict.SETTLED, "Go on.", look_ups=(1,))


def test_a_reply_with_no_verdict_is_a_failed_call_with_its_cost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    said_nothing = judged(look_up(), result="I would commit.", total_cost_usd=0.03)
    install_claude(tmp_path / "stub", monkeypatch, Rule(said_nothing))

    with pytest.raises(StandInError, match="no JSON object") as raised:
        _ask()

    assert (raised.value.cost_usd, raised.value.look_ups) == (0.03, (look_up(),))


@pytest.mark.parametrize(
    ("tools", "why"),
    [
        pytest.param((), "the look-ups did not start", id="none"),
        pytest.param(JUDGES_TOOLS[1:], "the look-ups did not start", id="one missing"),
        pytest.param(
            (*JUDGES_TOOLS, "Bash"),
            "the judge had a tool that is no look-up",
            id="one more",
        ),
        pytest.param(
            ("mcp__look_ups__write_file",),
            "the judge had a tool that is no look-up",
            id="another of the server's",
        ),
    ],
)
def test_a_judge_with_other_tools_than_the_look_ups_does_not_judge(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, tools: tuple[str, ...], why: str
) -> None:
    """Claude Code says that the call succeeded, and there is a verdict."""
    output = judged(tools=tools, total_cost_usd=0.03)
    install_claude(tmp_path / "stub", monkeypatch, Rule(output))

    with pytest.raises(StandInError) as raised:
        _ask()

    assert (str(raised.value), raised.value.cost_usd) == (why, 0.03)


def test_the_tools_the_judge_must_have_are_those_of_the_table() -> None:
    assert set(LOOK_UP_TOOLS) == set(LookUpName)


def test_the_hooks_call_is_in_an_empty_directory_that_goes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stub = install_claude(tmp_path / "stub", monkeypatch, Rule(judged()))

    reply = _ask()

    assert reply.judgement.text == "Run the review."
    [call] = stub.calls
    assert call.files == []
    assert not Path(call.directory).exists()


def test_a_call_with_a_directory_runs_there_and_has_its_limits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stub = install_claude(tmp_path / "stub", monkeypatch, Rule(judged()))
    work = tmp_path / "work"
    work.mkdir()
    before = time.time()

    _ask(work)

    [call] = stub.calls
    assert Path(call.directory) == work.resolve()
    assert call.option("--max-budget-usd") == "0.5"
    assert work.is_dir()
    assert call.sources is not None
    given = LookUpSources.model_validate_json(call.sources)
    # No look-up starts in the last quarter of the 40 seconds.
    assert given.until is not None and before + 30 <= given.until <= time.time() + 30
    assert given.model_copy(update={"until": None}) == SOURCES
