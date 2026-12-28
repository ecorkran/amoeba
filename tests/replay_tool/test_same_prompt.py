"""The prompt the replay builds from a transcript is the one the hook gave at that
moment (slice 321, Functional Requirements)."""

from __future__ import annotations

import os
import re
from datetime import timedelta
from pathlib import Path

import pytest
from cli.record_said_support import SESSION, FakeClock, records, write_config
from cli.stand_in_support import NO_PROJECT, give_standing_answer, run_stop, stub_model
from git_repo import commit_file, git
from installed_stub import LIST_STANDING, install_amoeba, standing_list, standing_row
from old_day_logs import log_line, write_day_log
from transcript_entries import (
    TOOL_USE,
    agent_said,
    dialog_answer,
    dialog_question,
    pm_prompt,
    stand_in_feedback,
    write_transcript,
)

from amoeba.cli.record_said_command import run_record_said
from amoeba.operations.stand_in import Judgement, Verdict
from amoeba.operations.stand_in_files import memory_directory
from amoeba.operations.stand_in_judge import prompt_of
from replay.commands import EXIT_DONE, main
from replay.kept import read_entry
from replay.sources import old_logs_directory

from .invented import the_set

QUESTION = "Both are done. Shall I push the branch?"
CHOICE = dialog_question("Merge or hold?", ("Hold", "Leaves it."), ("Merge", "Merges."))


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path.resolve() / "user"
    path.mkdir()
    monkeypatch.setenv("HOME", str(path))
    monkeypatch.setenv("UV_TOOL_BIN_DIR", str(path / "bin"))
    write_config()
    return path


def _repo(home: Path, clock: FakeClock) -> Path:
    """A repo with a rule and a memory file, both from an hour ago."""
    hour_ago = clock.now - timedelta(hours=1)
    repo = home / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    date = hour_ago.isoformat()
    commit_file(repo, "CLAUDE.md", "Keep it small. <!-- a note -->\n", "a", date=date)
    memory = memory_directory(repo)
    memory.mkdir(parents=True)
    for name in ("MEMORY.md", "parser.md"):
        (memory / name).write_text(f"Text of {name}.\n")
        os.utime(memory / name, (hour_ago.timestamp(), hour_ago.timestamp()))
    return repo


def _without_numbers(prompt: str) -> tuple[str, int]:
    """The prompt with each record's number taken out, and how many there were."""
    return re.subn(r"\bsaid \d+", "said N", prompt)


def test_the_replays_prompt_is_the_hooks(
    home: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    clock = FakeClock()
    now, repo = clock.now, _repo(home, clock)
    number = give_standing_answer("Commit without asking.")
    folder = memory_directory(repo).parent
    before = [
        pm_prompt("Build the parser.", "p1", now - timedelta(seconds=6)),
        agent_said("Merge or hold when done?", "a1", now - timedelta(seconds=5)),
        dialog_answer([CHOICE], {"Merge or hold?": "Hold"}, "d1", now),
        pm_prompt("Now build the printer.", "p2", now),
        agent_said("Which style?", "a2", now),
        stand_in_feedback("Take the short style.", 4),
        TOOL_USE,
    ]
    transcript = write_transcript(folder / f"{SESSION}.jsonl", *before)
    code = run_record_said(
        SESSION,
        str(transcript),
        str(repo),
        cf_run=NO_PROJECT,
        waiting=clock.waiting(),
    )
    assert (code, len(records())) == (0, 3)

    model = stub_model(monkeypatch, Judgement(Verdict.FOR_PM, "It is theirs."))
    hook_input = {
        "session_id": SESSION,
        "cwd": str(repo),
        "transcript_path": str(transcript),
        "last_assistant_message": QUESTION,
        "stop_hook_active": True,
    }
    assert run_stop(monkeypatch, capsys, hook_input)[0] == 0
    [hooks] = model.prompts

    # Later the user answers, and `build` sees only what was written down.
    later = now + timedelta(seconds=20)
    write_transcript(
        transcript,
        *before,
        agent_said(QUESTION, "a3", now),
        pm_prompt("Yes.", "p3", later),
    )
    given = standing_row(number, "Commit without asking.", given_at=now.isoformat())
    install_amoeba(home / "bin", {LIST_STANDING: standing_list(given)})
    write_day_log(old_logs_directory(), log_line(SESSION, now, repo, QUESTION))
    assert main(["build"]) == EXIT_DONE
    [entry_id] = the_set().entry_ids()
    known = read_entry(the_set(), entry_id).known
    assert known is not None

    replays = prompt_of(known)

    assert _without_numbers(replays) == _without_numbers(hooks)
    assert _without_numbers(hooks)[1] >= 3
    for part in ("a note", "Text of parser.md.", "Commit without", "Take the short"):
        assert part in hooks
