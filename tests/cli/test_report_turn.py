"""``amoeba report-turn`` as the hooks run it: it starts a child and exits (381, D2,
D3, D5)."""

from __future__ import annotations

import io
import json
import os
import socket
import time
from collections.abc import Sequence
from functools import partial
from pathlib import Path
from typing import Any

import pytest
from process_containment import contained_popen
from ps_fakes import CLIENT_PID, fake_ps, ps_printing

from amoeba.amoeba_script import resolve_amoeba_script
from amoeba.cli.report_turn_command import (
    REPORT_ENV_VAR,
    REPORT_TURN_COMMAND,
    run_report_turn,
)
from amoeba.client.client_file import ClientFile, write_client_file
from amoeba.config.home import logs_dir, state_layout
from amoeba.hub.certificate import make_certificate
from amoeba.operations.processes import WaitableChild, start_child
from amoeba.operations.stand_in import CHILD_ENV_VAR
from amoeba.operations.steps.models_report import REPORT_LINE_MAX_CHARS
from amoeba.upstream.squadron.faults import LaunchFailure
from amoeba.upstream.squadron.launch import LaunchError, LaunchLogs
from cli.report_turn_support import (
    CAPTURED_SESSION,
    MARKER,
    SpawnedReports,
    captured,
    files_holding,
    give_report,
    report_log,
    run_hook,
)

QUESTION = "Do you prefer the name Alpha or Beta?"
#: Longest a real child is waited for.
CHILD_END_SECONDS = 40.0


@pytest.mark.parametrize(
    ("name", "state", "line"),
    [
        ("user_prompt_submit", "working", None),
        ("pre_tool_use_ask", "waiting", QUESTION),
        ("post_tool_use_ask", "working", f"Answered: {QUESTION}"),
        ("notification_permission_prompt", "waiting", None),
        ("notification_dialog", "waiting", None),
        ("stop_failure", "idle", "The turn ended on an API error"),
    ],
)
def test_each_event_reports_its_state_and_line(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    name: str,
    state: str,
    line: str | None,
) -> None:
    before = time.monotonic_ns()

    hook_input = captured(name, tmp_path)
    code, spawned = run_hook(monkeypatch, hook_input)

    assert code == 0
    assert spawned.said() == [(state, line)]
    [report] = spawned.reports
    assert report["client_process"] == CLIENT_PID
    assert report["session"] == hook_input["session_id"]
    assert before <= report["hook_order"] <= time.monotonic_ns()
    [(argv, cwd, logs)] = spawned.calls
    assert argv == [str(resolve_amoeba_script()), REPORT_TURN_COMMAND, "--send"]
    assert cwd == tmp_path
    assert logs.stdout.parent.parent == logs_dir() / "report" / "children"
    assert capsys.readouterr() == ("", "")
    assert report_log() == []


@pytest.mark.parametrize(
    ("name", "changed"),
    [
        ("notification_idle_prompt", {}),
        ("stop", {}),
        ("pre_tool_use_ask", {"tool_name": "Bash"}),
        ("user_prompt_submit", {"hook_event_name": "SessionStart"}),
        ("user_prompt_submit", {"hook_event_name": None}),
        ("notification_permission_prompt", {"notification_type": ["x"]}),
    ],
)
def test_an_event_that_reports_nothing_starts_nothing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    changed: dict[str, object],
) -> None:
    code, spawned = run_hook(monkeypatch, captured(name, tmp_path, **changed))

    assert (code, spawned.calls, report_log()) == (0, [], [])


@pytest.mark.parametrize(
    "tool_input",
    [
        None,
        "{}",
        '{"questions": []}',
        '{"questions": [{}]}',
        '{"questions": [{"question": 7}]}',
    ],
    ids=["none", "empty", "no_question", "no_text", "a_number"],
)
def test_a_question_that_cannot_be_read_leaves_the_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, tool_input: str | None
) -> None:
    given = None if tool_input is None else json.loads(tool_input)
    asked = captured("pre_tool_use_ask", tmp_path, tool_input=given)
    answered = captured("post_tool_use_ask", tmp_path, tool_input=given)

    assert run_hook(monkeypatch, asked)[1].said() == [("waiting", None)]
    assert run_hook(monkeypatch, answered)[1].said() == [("working", None)]


@pytest.mark.parametrize("stdin", [f"{MARKER} not json", f'["{MARKER}"]', ""])
def test_input_that_is_not_a_json_object_is_one_line(
    monkeypatch: pytest.MonkeyPatch, stdin: str
) -> None:
    code, spawned = run_hook(monkeypatch, stdin)

    assert (code, spawned.calls) == (0, [])
    [line] = report_log()
    assert (line["session"], line["outcome"]) == (None, "failed")
    assert "not" in line["reason"]
    assert files_holding(MARKER) == []


def test_no_client_is_a_no_session_line_and_no_child(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    code, spawned = run_hook(
        monkeypatch,
        captured("user_prompt_submit", tmp_path),
        ps_runner=ps_printing("", returncode=1),
    )

    assert (code, spawned.calls) == (0, [])
    assert report_log() == [
        {
            "session": CAPTURED_SESSION,
            "outcome": "no_session",
            "reason": "ps exited 1",
        }
    ]


@pytest.mark.parametrize("send", [False, True], ids=["hook", "child"])
def test_the_stand_ins_own_model_session_reports_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, send: bool
) -> None:
    monkeypatch.setenv(CHILD_ENV_VAR, "1")
    give_report(monkeypatch)
    spawned = SpawnedReports()

    code = run_report_turn(send=send, spawner=spawned, ps_runner=fake_ps())

    assert (code, spawned.calls, report_log()) == (0, [], [])


@pytest.mark.parametrize(
    ("result", "reason"),
    [
        (LaunchError(LaunchFailure.SPAWN_ERROR, "OSError: disk full"), "disk full"),
        (RuntimeError(MARKER), "RuntimeError"),
    ],
    ids=["launch_error", "unexpected"],
)
def test_a_child_that_does_not_start_is_one_failed_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, result: object, reason: str
) -> None:
    code, _ = run_hook(
        monkeypatch,
        captured("user_prompt_submit", tmp_path),
        SpawnedReports(result),
    )

    assert code == 0
    [line] = report_log()
    assert (line["session"], line["outcome"]) == (CAPTURED_SESSION, "failed")
    assert reason in line["reason"]
    assert files_holding(MARKER) == []


def test_a_state_home_that_cannot_be_found_is_a_stderr_line(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv("AMOEBA_HOME", "relative/home")

    code, _ = run_hook(monkeypatch, captured("user_prompt_submit", tmp_path))

    assert code == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("amoeba report-turn: AmoebaHomeError")
    assert len(err.splitlines()) == 1


# --- with a real child --------------------------------------------------------------


class _RealChild:
    """``start_child``, contained, keeping the child and its command line."""

    def __init__(self) -> None:
        self.argv: list[str] = []
        self.child: WaitableChild | None = None

    def __call__(
        self, argv: Sequence[str], cwd: Path, logs: LaunchLogs
    ) -> WaitableChild | LaunchError:
        self.argv = list(argv)
        started = start_child(argv, cwd, logs, partial(contained_popen))
        assert not isinstance(started, LaunchError), started
        self.child = started
        return started

    def finish(self) -> int:
        assert self.child is not None
        return self.child.wait(CHILD_END_SECONDS)


def _hook_with_a_real_child(
    monkeypatch: pytest.MonkeyPatch, hook_input: dict[str, Any]
) -> tuple[_RealChild, float]:
    """The hook, starting a real child; the child, and the seconds the hook took."""
    spawner = _RealChild()
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(hook_input)))
    began = time.monotonic()
    assert run_report_turn(send=False, spawner=spawner, ps_runner=fake_ps()) == 0
    return spawner, time.monotonic() - began


def test_a_question_of_5_mb_starts_the_child_with_a_line_of_200(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    questions = [{"question": MARKER + "q" * 5_000_000}]
    hook_input = captured(
        "pre_tool_use_ask", tmp_path, tool_input={"questions": questions}
    )

    spawner, _ = _hook_with_a_real_child(monkeypatch, hook_input)
    # A child that was given no config fails, and says so without the line.
    assert spawner.finish() == 0

    assert MARKER not in " ".join(spawner.argv)
    [line] = report_log()
    assert line["outcome"] == "failed"
    assert files_holding(MARKER) == []
    [(state, cut)] = run_hook(monkeypatch, hook_input)[1].said()
    assert state == "waiting"
    assert cut is not None
    assert len(cut) == REPORT_LINE_MAX_CHARS


def test_the_hook_does_not_wait_for_a_hub_that_never_answers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    layout = state_layout()
    layout.client_file.parent.mkdir(parents=True, exist_ok=True)
    make_certificate(layout.pinned_cert, tmp_path / "key.pem")
    with socket.create_server(("127.0.0.1", 0)) as silent:
        address = f"127.0.0.1:{silent.getsockname()[1]}"
        write_client_file(
            layout.client_file, ClientFile(address=address, machine="alpha", token="t")
        )

        spawner, took = _hook_with_a_real_child(
            monkeypatch, captured("user_prompt_submit", tmp_path)
        )

        assert took < 1.0
        assert spawner.child is not None
        assert spawner.child.poll() is None
    # Closed now, so the child's one attempt ends without its whole wait.
    assert spawner.finish() == 0


def test_the_report_is_not_left_in_the_hooks_own_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run_hook(monkeypatch, captured("user_prompt_submit", tmp_path))

    assert REPORT_ENV_VAR not in os.environ
