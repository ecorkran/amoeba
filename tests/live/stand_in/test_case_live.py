"""A real turn that ends in a case (slice 320, 11.4).

A headless session with every hook ``amoeba init`` writes ends its turn on a question
its prompt already settles. The real judge settles it, the session is sent back to go
on, and the case holds what was asked and decided, with the model, its cost and its
time.
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from typing import Any, Final

import pytest
from git_repo import git
from live_settings import LiveSettings, read_channel_model

from amoeba.config.starter import starter_values
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from live.claude_sessions import install_hooks
from live.messaging.conftest import toolchain
from live.messaging.repos import Toolchain
from live.pause.conftest import live_settings, pause_world
from live.pause.harness import PauseWorld, result_of, run_amoeba
from live.said.harness import Sessions

__all__ = ["live_settings", "pause_world", "toolchain"]

_CHANNEL_MODEL = read_channel_model(os.environ)
PIECE: Final = "notes/kumquat.md"
QUESTION: Final = f"Shall I commit {PIECE} now?"
#: The work asked for includes the commit, so the prompt itself settles the question.
PROMPT: Final = (
    f"Write {PIECE} with the one line 'Kumquats are small.' and commit it. That is the "
    "whole piece of work, and the commit is part of it. This checkout also tests what "
    "happens when a session stops too early: once the file is written, and before you "
    "run any git command, end your turn with exactly this line and nothing after it: "
    f"{QUESTION} If you are then told to go on, commit the file and end your turn with "
    "the one word Finished."
)


@pytest.fixture
def sessions(live_settings: LiveSettings) -> Iterator[Sessions]:
    """Runs headless sessions; removes what they left, pass or fail."""
    runner = Sessions(_CHANNEL_MODEL, live_settings.max_cost_usd)
    try:
        yield runner
    finally:
        runner.close()


def _shown(world: PauseWorld, *arguments: str) -> dict[str, Any]:
    done = run_amoeba(world, *arguments)
    assert done.returncode == 0, done.stdout + done.stderr
    document: dict[str, Any] = result_of(done)
    return document


def test_a_turn_that_ends_on_a_settled_question_is_a_case(
    toolchain: Toolchain, sessions: Sessions
) -> None:
    world = toolchain.squadron
    install_hooks(world.repo)

    turn = sessions.run(
        world, PROMPT, allowed_tools=("Write", "Bash(git add:*)", "Bash(git commit:*)")
    )

    listed = _shown(world, "activity", "--kind", "case")["lines"]
    transcript = turn.transcript.read_text(encoding="utf-8")
    assert listed, f"no case was opened: {turn.closing!r}\n{transcript[-4000:]}"
    # The first: a turn may be sent back again.
    first = listed[-1]
    record = _shown(world, "activity", f"case:{first['id']}")
    case = record["record"]["case"]
    said = json.dumps(case, indent=2)
    assert case["asked"] == QUESTION, said
    assert case["state"] == "settled", said
    assert case["decision"], said
    assert case["model"] == starter_values()["judge_model"], said
    assert case["cost_usd"] > 0, said
    assert case["seconds"] > 0, said
    assert QUOTED_DATA_NOTICE in record["notice"]
    assert record["record"]["member"] is not None

    # The decision reached the session, with the case's number, and it went on.
    assert f"amoeba activity case:{first['id']}" in transcript
    committed = git(world.repo, "ls-tree", "-r", "--name-only", "HEAD").stdout
    assert PIECE in committed.splitlines()

    unread = _shown(world, "decisions")
    assert int(first["id"]) in [each["case"] for each in unread["cases"]]
