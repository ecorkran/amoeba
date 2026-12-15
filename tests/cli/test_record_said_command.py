"""``amoeba record-said`` as the hooks run it: it starts a child and exits (271, D1)."""

from __future__ import annotations

import io
import json
import subprocess
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest
from process_containment import contained_popen, pids_naming, stop_processes_naming
from transcript_entries import pm_prompt, write_transcript

from amoeba.amoeba_script import AmoebaScriptMissing, resolve_amoeba_script
from amoeba.cli import record_said_command
from amoeba.cli.record_said_command import RECORD_SAID_COMMAND, run_record_said
from amoeba.config.home import logs_dir
from amoeba.operations.stand_in import CHILD_ENV_VAR
from amoeba.upstream.squadron.faults import LaunchFailure
from amoeba.upstream.squadron.launch import LaunchError, LaunchLogs
from cli.record_said_support import MARKER, SESSION, failures, records, write_config

#: Longest the real child is waited for: its wait, and room for its calls.
CHILD_END_SECONDS = 40.0


class _Spawned:
    """A spawner that records what it was asked to start."""

    def __init__(self, result: object = None) -> None:
        self.calls: list[tuple[list[str], Path, LaunchLogs]] = []
        self._result = result

    def __call__(self, argv: Sequence[str], cwd: Path, logs: LaunchLogs) -> Any:
        self.calls.append((list(argv), cwd, logs))
        return self._result


def _input(tmp_path: Path, **changed: object) -> str:
    hook_input: dict[str, object] = {
        "session_id": SESSION,
        "transcript_path": str(tmp_path / "s.jsonl"),
        "cwd": str(tmp_path),
        "prompt": MARKER,
        **changed,
    }
    return json.dumps({key: value for key, value in hook_input.items() if value})


def _hook(
    monkeypatch: pytest.MonkeyPatch, stdin: str, spawner: _Spawned | None = None
) -> tuple[int, _Spawned]:
    spawned = spawner or _Spawned()
    monkeypatch.setattr("sys.stdin", io.StringIO(stdin))
    return run_record_said(None, None, None, spawner=spawned), spawned


def test_the_hook_starts_a_child_that_is_not_given_the_prompt(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    code, spawned = _hook(monkeypatch, _input(tmp_path))

    assert code == 0
    [(argv, cwd, logs)] = spawned.calls
    assert argv == [
        str(resolve_amoeba_script()),
        RECORD_SAID_COMMAND,
        f"--session={SESSION}",
        f"--transcript={tmp_path / 's.jsonl'}",
        f"--directory={tmp_path}",
    ]
    assert cwd == tmp_path
    assert logs.stdout.parent == logs_dir() / "said" / "children"
    assert logs.stdout.name.endswith(".stdout.log")
    assert logs.stderr.name.endswith(".stderr.log")
    assert capsys.readouterr() == ("", "")
    assert failures() == []


@pytest.mark.parametrize(
    ("changed", "reason"),
    [
        ({"session_id": None}, "no session_id"),
        ({"transcript_path": None}, "no transcript_path"),
        ({"cwd": None}, "no cwd"),
    ],
    ids=["no_session", "no_transcript", "no_cwd"],
)
def test_input_missing_a_value_is_one_line_and_exit_0(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    changed: dict[str, object],
    reason: str,
) -> None:
    code, spawned = _hook(monkeypatch, _input(tmp_path, **changed))

    assert (code, spawned.calls) == (0, [])
    [line] = failures()
    assert reason in line["reason"]
    assert MARKER not in json.dumps(line)


@pytest.mark.parametrize("stdin", [f"{MARKER} not json", f'["{MARKER}"]', ""])
def test_input_that_is_not_a_json_object_is_one_line(
    monkeypatch: pytest.MonkeyPatch, stdin: str
) -> None:
    code, spawned = _hook(monkeypatch, stdin)

    assert (code, spawned.calls) == (0, [])
    [line] = failures()
    assert line["session"] is None
    assert MARKER not in json.dumps(line)


def test_no_script_is_one_line(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def missing() -> Path:
        raise AmoebaScriptMissing("not there")

    monkeypatch.setattr(record_said_command, "resolve_amoeba_script", missing)

    code, spawned = _hook(monkeypatch, _input(tmp_path))

    assert (code, spawned.calls) == (0, [])
    [line] = failures()
    assert (line["session"], line["reason"]) == (SESSION, "AmoebaScriptMissing")


def test_a_child_that_does_not_start_is_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    failed = _Spawned(LaunchError(LaunchFailure.SPAWN_ERROR, "OSError: disk full"))

    code, _ = _hook(monkeypatch, _input(tmp_path), failed)

    assert code == 0
    [line] = failures()
    assert "disk full" in line["reason"]


@pytest.mark.parametrize("session", [None, SESSION], ids=["hook", "child"])
def test_the_stand_ins_own_session_starts_and_records_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, session: str | None
) -> None:
    monkeypatch.setenv(CHILD_ENV_VAR, "1")
    monkeypatch.setattr("sys.stdin", io.StringIO(_input(tmp_path)))
    spawned = _Spawned()

    code = run_record_said(
        session, str(tmp_path / "s.jsonl"), str(tmp_path), spawner=spawned
    )

    assert (code, spawned.calls, failures()) == (0, [], [])


def test_a_state_home_that_cannot_be_found_is_a_stderr_line(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv("AMOEBA_HOME", "relative/home")

    code, _ = _hook(monkeypatch, _input(tmp_path))

    assert code == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("amoeba record-said: AmoebaHomeError")
    assert len(err.splitlines()) == 1


def test_the_command_exits_while_its_child_is_still_looking(tmp_path: Path) -> None:
    write_config()
    transcript = write_transcript(tmp_path / "s.jsonl")
    hook_input = _input(tmp_path)
    try:
        parent = contained_popen(
            [str(resolve_amoeba_script()), RECORD_SAID_COMMAND],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=tmp_path,
            text=True,
        )
        out, err = parent.communicate(hook_input, timeout=CHILD_END_SECONDS)
        running = _child_pids(transcript)
        # Written after the command ended, as Claude Code writes the entry.
        entry = pm_prompt("merge it now", "p1")
        write_transcript(transcript, {**entry, "timestamp": _now()})

        assert (parent.returncode, out, err) == (0, "", "")
        assert running
        deadline = time.monotonic() + CHILD_END_SECONDS
        while _child_pids(transcript) and time.monotonic() < deadline:
            time.sleep(0.2)
        assert not _child_pids(transcript)
        assert [record.text for record in records()] == ["merge it now"]
        assert failures() == []
    finally:
        stop_processes_naming([str(transcript)])


def _now() -> str:
    from datetime import UTC, datetime

    from transcript_entries import stamp

    return stamp(datetime.now(UTC))


def _child_pids(transcript: Path) -> Sequence[int]:
    listing = subprocess.run(  # noqa: S603 - a fixed read of the process table
        ["/bin/ps", "-axo", "pid=,ppid=,etime=,command="],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return pids_naming(listing, [str(transcript)])
