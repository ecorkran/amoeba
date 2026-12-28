"""``build``: the set from fixture logs, cases and transcripts (slice 321, D3, D10)."""

from __future__ import annotations

import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import replay_home
from live_environment import process_environment
from old_day_logs import log_line, write_day_log
from replay_home import ANSWER, ASKED, GLOBAL_RULE, QUESTION, RULE_THEN, write_home
from transcript_entries import pm_prompt, transcript_lines

from replay import build as build_module
from replay.commands import EXIT_DONE, EXIT_STOPPED, main
from replay.files import SetFiles
from replay.git_calls import GitFailed
from replay.kept import read_entry, write_label
from replay.records import Entry, EntryState, LeftOut
from replay.sources import read_day_logs

from .invented import label, the_set

NOW = datetime.now(UTC)
PAST = NOW - timedelta(days=2)


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path.resolve() / "home"
    path.mkdir()
    write_home(path, NOW)
    for name in ("HOME", "AMOEBA_HOME"):
        monkeypatch.setenv(name, str(path))
    monkeypatch.setenv("UV_TOOL_BIN_DIR", str(path / "bin"))
    return path


def _entries() -> dict[str, Entry]:
    """The set's entries by their sessions."""
    files = the_set()
    entries = [read_entry(files, entry_id) for entry_id in files.entry_ids()]
    found = {entry.record.session: entry for entry in entries}
    assert len(found) == len(entries)
    return found


def _day_logs() -> list[str]:
    return [log.path.stem for log in read_day_logs()]


def _transcript(home: Path, session: str) -> Path:
    [path] = home.glob(f".claude/projects/*/{session}.jsonl")
    return path


def test_each_hand_off_becomes_an_entry(home: Path) -> None:
    assert main(["build"]) == EXIT_DONE

    entries = _entries()
    assert {session: entry.state for session, entry in entries.items()} == {
        "pushes": EntryState.TO_LABEL,
        "chooses": EntryState.TO_LABEL,
        "cased": EntryState.TO_LABEL,
        "waits": EntryState.WAITING,
        "today": EntryState.WAITING,
        "untold": EntryState.LEFT_OUT,
        "reworded": EntryState.LEFT_OUT,
        "moved": EntryState.LEFT_OUT,
    }
    assert entries["untold"].left_out is LeftOut.NO_TRANSCRIPT
    assert entries["untold"].record.fields["message"] == QUESTION
    assert entries["reworded"].left_out is LeftOut.NO_CLOSING_MESSAGE
    assert entries["moved"].left_out is LeftOut.DIRECTORY_GONE


def test_an_entry_has_what_was_known_then(home: Path) -> None:
    main(["build"])

    entry = _entries()["pushes"]

    assert entry.known is not None and entry.repo is not None
    assert entry.known.message == QUESTION
    assert entry.known.requests == (ASKED,)
    assert RULE_THEN in entry.known.rules
    assert GLOBAL_RULE in entry.known.rules
    assert [answer.number for answer in entry.known.standing] == [1]
    assert [record.project_id for record in entry.said or ()] == ["m1"]
    assert [reply.words for reply in entry.replies or ()] == [ANSWER]
    assert _entries()["chooses"].repo is None


def test_built_twice_adds_nothing(
    home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    logs = home / "logs" / "stand-in"
    kept = {path.name: path.read_bytes() for path in logs.iterdir()}
    main(["build"])
    before = _entries()
    capsys.readouterr()
    # As after a build that was killed before it deleted the day files.
    for name, content in kept.items():
        (logs / name).write_bytes(content)

    assert main(["build"]) == EXIT_DONE

    assert capsys.readouterr().out.startswith("added: 0\n")
    assert _entries() == before


def test_only_a_day_that_is_over_and_all_in_the_set_goes(
    home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    torn = write_day_log(
        home / "logs" / "stand-in",
        log_line("pushes", PAST - timedelta(days=1), home / "repo", QUESTION),
        tail='{"at": "20',
    )

    main(["build"])

    assert _day_logs() == [torn.stem, f"{NOW:%Y-%m-%d}"]
    out = capsys.readouterr().out
    assert f"cannot be read: {torn} (1)" in out
    assert f"removed, its hand-offs are in the set: {PAST:%Y-%m-%d}.jsonl" in out


def test_an_empty_log_directory_goes(home: Path) -> None:
    [today] = (home / "logs" / "stand-in").glob(f"{NOW:%Y-%m-%d}.jsonl")
    today.unlink()

    main(["build"])

    assert not (home / "logs" / "stand-in").exists()


def test_a_killed_build_is_finished_by_the_next(
    home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    written: list[str] = []
    write_entry = build_module.write_entry

    def killed_at_the_third(files: SetFiles, entry: Entry) -> None:
        if len(written) == 2:
            raise KeyboardInterrupt
        written.append(entry.id)
        write_entry(files, entry)

    with monkeypatch.context() as patched:
        patched.setattr(build_module, "write_entry", killed_at_the_third)
        assert main(["build"]) == EXIT_STOPPED
    assert the_set().entry_ids() == sorted(written)
    assert len(_day_logs()) == 2

    assert main(["build"]) == EXIT_DONE
    assert len(_entries()) == 8


def test_a_hand_off_git_failed_for_is_tried_again(
    home: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    repo_then = build_module.repo_then

    def fails_in_the_repo(directory: Path, when: datetime) -> object:
        if directory.name == "repo":
            raise GitFailed("git rev-parse took more than 60 seconds")
        return repo_then(directory, when)

    with monkeypatch.context() as patched:
        patched.setattr(build_module, "repo_then", fails_in_the_repo)
        assert main(["build"]) == EXIT_DONE
    out = capsys.readouterr().out
    assert "not added, because git failed: 4" in out
    assert "the last failure: git rev-parse took more than 60 seconds" in out
    assert set(_entries()) == {"chooses", "untold", "reworded", "moved"}
    assert len(_day_logs()) == 2

    main(["build"])
    assert len(_entries()) == 8
    assert _day_logs() == [f"{NOW:%Y-%m-%d}"]


def test_a_waiting_entry_finds_its_reply_or_loses_its_transcript(home: Path) -> None:
    main(["build"])
    [reply] = transcript_lines(pm_prompt(ANSWER, "p9", NOW))
    path = _transcript(home, "waits")
    path.write_text(f"{path.read_text()}\n{reply}\n")
    _transcript(home, "today").unlink()

    main(["build"])

    found, lost = _entries()["waits"], _entries()["today"]
    assert found.state is EntryState.TO_LABEL
    assert [reply.words for reply in found.replies or ()] == [ANSWER]
    assert (lost.state, lost.left_out) == (EntryState.LEFT_OUT, LeftOut.NO_TRANSCRIPT)
    assert lost.known is not None and lost.known.message == QUESTION


def test_a_known_case_is_not_asked_for_again(home: Path) -> None:
    main(["build"])
    calls = home / "bin" / "amoeba-calls.log"
    calls.unlink()

    main(["build"])

    assert f"activity case:{replay_home.CASE} -j" not in calls.read_text().splitlines()


def test_an_entry_goes_with_its_label_a_year_after_its_hand_off(home: Path) -> None:
    files = the_set()
    main(["build"])
    entry_id = _entries()["pushes"].id
    write_label(files, entry_id, label())

    later = NOW + timedelta(days=364)
    assert build_module.build(files, later).aged == 7
    assert (files.entry_ids(), files.label_ids()) == ([_entries()["today"].id], [])


def test_a_failure_of_the_installed_amoeba_writes_nothing(
    home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (home / "bin" / "amoeba-answers.json").write_text("{}")

    assert main(["build"]) == EXIT_STOPPED

    assert "exited 1" in capsys.readouterr().err
    assert the_set().entry_ids() == []
    assert len(_day_logs()) == 2


def test_no_text_of_a_hand_off_is_printed(
    home: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["build"])

    printed = "".join(capsys.readouterr())
    for text in (ASKED, QUESTION, ANSWER, RULE_THEN, GLOBAL_RULE):
        assert text not in printed


def test_the_walkthroughs_small_set(tmp_path: Path) -> None:
    home = tmp_path / "h"
    home.mkdir()
    environment = process_environment(
        os.environ,
        HOME=str(home),
        AMOEBA_HOME=str(home),
        UV_TOOL_BIN_DIR=str(home / "bin"),
    )

    def run(*arguments: str) -> list[str]:
        done = subprocess.run(
            [sys.executable, *arguments],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
            env=environment,
        )
        assert (done.returncode, done.stderr) == (0, "")
        return done.stdout.splitlines()

    run(str(Path(replay_home.__file__)), str(home))
    first, second = run("-m", "replay", "build"), run("-m", "replay", "build")

    assert first[0] == "added: 8"
    assert first[1].startswith("removed, its hand-offs are in the set: ")
    assert first[2:] == [
        "waiting for a reply: 2",
        "to be labelled: 3",
        "usable: 0",
        "left out: 3",
        "  directory_gone: 1",
        "  no_closing_message: 1",
        "  no_transcript: 1",
    ]
    assert second == ["added: 0", *first[2:]]
