"""Where the replay set is, its lock and how it is deleted (slice 321, D2)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
from live_environment import process_environment
from process_containment import contained_popen

from replay.commands import build_parser, main
from replay.errors import ReplayError
from replay.files import SetFiles, open_set
from replay.kept import (
    append_result,
    read_entry,
    write_entry,
    write_label,
    write_run,
    write_sample,
)
from replay.records import RunInfo, RunResult, Sample

from .invented import entry, label, the_set

#: A right command line for each command, without what a test adds.
COMMAND_LINES = {
    "build": ["build"],
    "clear": ["clear", "--yes"],
    "label": ["label", "--max-cost", "1"],
    "run": ["run", "--continue", "r1", "--max-cost", "1"],
    "show": ["show", "e1"],
}

#: Takes the set, leaves something in ``work/`` and holds on.
_HOLDER = """
import sys, time
from replay.files import open_set
with open_set() as files:
    files.new_work_directory("half").joinpath("file").write_text("x")
    print("held", flush=True)
    time.sleep(120)
"""


def _commands() -> list[str]:
    parser = build_parser()
    [commands] = [action for action in parser._actions if action.choices]  # pyright: ignore[reportPrivateUsage]
    return sorted(str(name) for name in commands.choices or ())


def _fill(files: SetFiles) -> None:
    write_entry(files, entry("e1"))
    write_label(files, "e1", label())
    write_sample(files, Sample(groups={}))
    for run_id in ("r1", "r2"):
        write_run(
            files,
            RunInfo(
                id=run_id,
                sample=False,
                baseline=False,
                model="sonnet",
                seconds=90,
                prompts_hash="0",
                entries={"e1": 1},
                unlabelled=0,
            ),
        )
        append_result(files, run_id, RunResult(entry="e1", number=1, failure="x"))


def test_every_command_has_a_line_here() -> None:
    assert _commands() == sorted(COMMAND_LINES)


@pytest.mark.parametrize("command", _commands())
@pytest.mark.parametrize("linked", [False, True], ids=["checkout", "worktree"])
def test_a_command_refuses_a_checkout_and_makes_nothing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    command: str,
    linked: bool,
) -> None:
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    if linked:
        (checkout / ".git").write_text("gitdir: /elsewhere\n")
    else:
        (checkout / ".git").mkdir()
    home = checkout / "deep" / "home"
    monkeypatch.setenv("AMOEBA_HOME", str(home))

    assert main(COMMAND_LINES[command]) == 1

    error = capsys.readouterr().err
    assert str(checkout.resolve()) in error and error.count("\n") == 1
    assert not (checkout / "deep").exists()


def test_a_home_that_cannot_be_named_is_one_line(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("AMOEBA_HOME", "relative")

    assert main(["clear", "--yes"]) == 1
    assert "must be an absolute path" in capsys.readouterr().err


def test_one_command_at_a_time_and_a_killed_one_leaves_nothing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    holder = contained_popen(
        [sys.executable, "-c", _HOLDER],
        stdout=subprocess.PIPE,
        text=True,
        env=process_environment(os.environ, AMOEBA_HOME=os.environ["AMOEBA_HOME"]),
    )
    assert holder.stdout is not None
    assert holder.stdout.readline() == "held\n"
    files = the_set()

    assert main(["clear", "--yes"]) == 1
    assert "another replay command is running" in capsys.readouterr().err
    assert (files.work / "half" / "file").exists()

    holder.kill()
    holder.wait(timeout=10)
    with open_set() as opened:
        assert not opened.work.exists()


def test_a_run_killed_before_it_was_written_down_is_removed() -> None:
    with open_set() as files:
        _fill(files)
        begun = files.run_ids()
        (files.runs / "r9").mkdir()

    with open_set() as files:
        assert files.run_ids() == begun


def test_a_run_that_cannot_be_read_names_how_to_delete_it_alone(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with open_set() as files:
        _fill(files)
        files.run_info("r1").write_text("{")

    assert main(["run", "--continue", "r1", "--max-cost", "1"]) == 1
    assert "`clear --run r1 --yes` deletes this run alone" in capsys.readouterr().err


def test_the_set_is_private() -> None:
    with open_set() as files:
        _fill(files)
        work = files.new_work_directory("a")
        assert work.is_dir()
        for path in files.root.rglob("*"):
            assert path.stat().st_mode & 0o077 == 0, path
        assert files.root.stat().st_mode & 0o777 == 0o700
        assert files.entry("e1").stat().st_mode & 0o777 == 0o600
    assert not work.exists()


def test_a_write_that_is_killed_leaves_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    def killed(_self: Path, _target: Path) -> Path:
        raise KeyboardInterrupt

    with open_set() as files:
        monkeypatch.setattr(Path, "replace", killed)
        with pytest.raises(KeyboardInterrupt):
            write_entry(files, entry("e1"))
        monkeypatch.undo()
        assert files.entry_ids() == []
    monkeypatch.setenv("AMOEBA_HOME", str(files.root.parent))
    with open_set() as again:
        assert list(again.entries.iterdir()) == []


def test_clear_deletes_the_set() -> None:
    with open_set() as files:
        _fill(files)

    assert main(["clear", "--yes"]) == 0
    assert not files.root.exists()


def test_clear_labels_keeps_the_entries_and_nothing_else() -> None:
    with open_set() as files:
        _fill(files)
        filled = read_entry(files, "e1")

    assert main(["clear", "--labels", "--yes"]) == 0

    kept = {path.name for path in files.root.iterdir()}
    assert kept == {"entries", "lock"}
    assert read_entry(files, "e1") == filled


def test_clear_run_deletes_that_run_alone(capsys: pytest.CaptureFixture[str]) -> None:
    with open_set() as files:
        _fill(files)

    assert main(["clear", "--run", "r1", "--yes"]) == 0
    assert files.run_ids() == ["r2"]
    assert files.sample.exists() and files.label_ids() == ["e1"]

    assert main(["clear", "--run", "../entries", "--yes"]) == 1
    assert "there is no run" in capsys.readouterr().err
    assert files.entry_ids() == ["e1"]


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["unknown"],
        ["clear"],
        ["clear", "--labels"],
        ["clear", "--run", "r1"],
        ["clear", "--labels", "--run", "r1", "--yes"],
    ],
)
def test_a_wrong_command_line_exits_2(arguments: list[str]) -> None:
    with pytest.raises(SystemExit) as raised:
        main(arguments)

    assert raised.value.code == 2
    assert not the_set().root.exists()


def test_the_lock_is_not_taken_twice_in_one_process() -> None:
    with open_set(), pytest.raises(ReplayError, match="only one"), open_set():
        pass
