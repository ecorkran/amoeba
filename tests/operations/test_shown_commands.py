"""The commands shown for a question or a run (slice 383, D2): a shell splits each back
into the words it was built from."""

from __future__ import annotations

import shlex
from pathlib import Path

import pytest

from amoeba.operations.shown_commands import (
    answer_case_command,
    answer_command,
    dismiss_case_command,
    dismiss_command,
    handle_pause_command,
    prune_run_command,
    resume_run_command,
    take_recommendation_command,
)
from amoeba.store.models import QuestionKey

DIRECTORY = Path("/work/the PM's $repo; `x`")
KEY = QuestionKey("run-1; ls", "2026-11-10T08:00:00+00:00")
CD = ["cd", str(DIRECTORY), "&&"]


@pytest.mark.parametrize(
    ("command", "words"),
    [
        (
            resume_run_command(DIRECTORY, "run-1"),
            [*CD, "sq", "run", "--resume", "run-1"],
        ),
        (
            handle_pause_command("run-1", DIRECTORY),
            [*CD, "amoeba", "handle-pause", "run-1"],
        ),
        (prune_run_command(KEY.run_id), ["sq", "runs", "prune", KEY.run_id]),
        (
            answer_command(KEY)[: answer_command(KEY).index(" --text")],
            ["amoeba", "answer", KEY.run_id, "--paused-at", KEY.paused_at],
        ),
        (
            dismiss_command(KEY)[: dismiss_command(KEY).index(" --reason")],
            ["amoeba", "dismiss", KEY.run_id, "--paused-at", KEY.paused_at],
        ),
        (
            answer_case_command(12),
            ["amoeba", "answer", "case:12", "--text", "<your answer>"],
        ),
        (
            take_recommendation_command(12),
            ["amoeba", "answer", "case:12", "--recommended"],
        ),
        (dismiss_case_command(12), ["amoeba", "dismiss", "case:12"]),
    ],
)
def test_a_shell_splits_a_command_into_the_words_it_was_built_from(
    command: str, words: list[str]
) -> None:
    assert shlex.split(command) == words
