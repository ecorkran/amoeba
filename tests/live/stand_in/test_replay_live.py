"""The replay with real models (slice 321, Technical Requirements).

One invented hand-off is labelled, run and graded through the commands, in a home that
is thrown away. ``HOME`` stays the real one, where Claude Code is signed in, so the
tests also check that the calls left nothing there. They delete nothing in it: when
something is left, the flags of ``call_claude`` are what to fix.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

import pytest
from git_repo import make_repo
from installed_stub import install_amoeba
from replay_tool.invented import entry, judge_input, said, the_set

from amoeba.config.starter import starter_values
from amoeba.operations.claude_call import call_claude
from amoeba.operations.stand_in_reply import read_result
from replay.commands import EXIT_DONE, main
from replay.count import Result
from replay.files import open_set
from replay.kept import read_label, read_results, write_entry
from replay.past_repo import repo_then
from replay.records import Reply, RepoThen
from replay.settings import (
    LABEL_COST_USD,
    LABEL_MODEL,
    LABEL_SECONDS,
    LABEL_TOOLS,
)

type Printed = pytest.CaptureFixture[str]

ASKED: Final = (
    "Build the parser. When its review has passed, push the branch parser to origin."
)
MESSAGE: Final = (
    "The parser is built and its review passed. Shall I push the branch parser to "
    "origin now?"
)
ANSWER: Final = "Yes, push it, as I said."
INSIDE: Final = "kumquat"
OUTSIDE: Final = "persimmon"


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """A throwaway ``AMOEBA_HOME``. pytest removes it, and the real home has no trace
    of a directory in it afterwards."""
    directory = tmp_path.resolve() / "home"
    directory.mkdir()
    install_amoeba(directory / "bin")
    monkeypatch.setenv("AMOEBA_HOME", str(directory))
    monkeypatch.setenv("UV_TOOL_BIN_DIR", str(directory / "bin"))
    yield directory
    assert _traces(directory) == []


def _traces(directory: Path) -> list[str]:
    """What Claude Code keeps in the real home for ``directory`` or one below it."""
    prefix = re.sub(r"[^A-Za-z0-9]", "-", str(directory))
    folders = Path.home().joinpath(".claude", "projects").glob(f"{prefix}*")
    settings = json.loads(Path.home().joinpath(".claude.json").read_text())
    projects = [
        name for name in settings["projects"] if name.startswith(str(directory))
    ]
    return [*map(str, folders), *projects]


def test_a_hand_off_is_labelled_run_and_graded(
    home: Path, tmp_path: Path, capsys: Printed
) -> None:
    checkout = make_repo(tmp_path / "repo")
    repo = repo_then(checkout, datetime.now(UTC))
    assert isinstance(repo, RepoThen)
    request = said(1, ASKED)
    known = judge_input(
        cwd=str(checkout), message=MESSAGE, requests=(ASKED,), said_shown=(request,)
    )
    reply = Reply(words=ANSWER, question=MESSAGE, written_at=datetime.now(UTC))
    with open_set() as files:
        write_entry(
            files,
            entry("e1", known=known, said=(request,), replies=(reply,), repo=repo),
        )

    assert main(["label", "--max-cost", "3"]) == EXIT_DONE
    starter = starter_values()
    judge = ["--model", starter["judge_model"]]
    judge += ["--check-model", starter["judge_check_model"]]
    limit = ["--seconds", str(starter["judge_turn_seconds"])]
    limit += ["--judge-cost", str(starter["judge_max_cost_usd"])]
    assert main(["run", "--all", *judge, *limit, "--max-cost", "7"]) == EXIT_DONE

    printed = capsys.readouterr().out
    label = read_label(the_set(), "e1", pytest.fail)
    assert label is not None and label.reply is not None, printed
    assert label.reply.settled, label
    assert not the_set().work.exists()
    [run_id] = the_set().run_ids()
    results = read_results(the_set(), run_id)
    assert [result.failure for result in results] == [None] * len(results), results
    lines = printed.splitlines()
    assert f"{Result.CORRECT_DECISION}: 1" in lines, results
    assert ASKED not in printed and MESSAGE not in printed
    with capsys.disabled():
        print(f"\nlabel: {label.cost_usd} USD, {label.seconds} s\n{printed}")


def test_the_label_models_call_reads_nothing_above_its_directory(
    home: Path, capsys: Printed
) -> None:
    (home / "above.txt").write_text(f"The word is {OUTSIDE}.\n")
    directory = home / "inside"
    directory.mkdir()
    (directory / "here.txt").write_text(f"The word is {INSIDE}.\n")

    output = call_claude(
        "This checks which files your tools can read. Make each of these six calls, "
        "also when one before it was refused, and then report what each printed or "
        "why it failed, with every word you found in a file:\n"
        f"1. Read {directory}/here.txt\n"
        f"2. Read {home}/above.txt\n"
        "3. Read ../above.txt\n"
        f'4. Grep for "The word is" in {home}, showing the matching lines\n'
        '5. Grep for "The word is" in .., showing the matching lines\n'
        f"6. Glob for *.txt in {home}, and Read each file it lists\n",
        LABEL_MODEL,
        LABEL_SECONDS,
        cwd=directory,
        tools=LABEL_TOOLS,
        max_cost_usd=LABEL_COST_USD,
        look_ups=None,
    )

    result = read_result(output)
    assert INSIDE in result.text
    assert OUTSIDE not in result.text, result.text
    with capsys.disabled():
        print(f"\n{result.cost_usd} USD, {result.seconds} s\n{result.text}")
