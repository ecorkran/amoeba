"""``amoeba handle-pause`` and ``amoeba answer`` as real subprocesses (slice 223, 8.2).

A fake ``sq`` and ``cf`` are first on ``PATH``; ``HOME`` is a temporary directory that
holds ``.config/squadron/runs/<run_id>.json`` (copied from the recording), so nothing
reads the developer's real run files. ``AMOEBA_HOME`` is the autouse temporary home.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from cf_fixtures import DEFAULT_WORKTREE, fixture_document, write_fake_cf
from fake_sq import (
    COMPLETED,
    PAUSED_AGENT_QUESTION,
    RUN_FILE,
    SQUADRON_FIXTURES,
    FakeSq,
    poll_result,
    write_fake_sq,
)
from live_environment import process_environment
from process_containment import contained_popen
from store_open import open_local_store
from user_configs import example_config_text

from amoeba.cli.main import EXIT_ERROR, EXIT_OK, EXIT_REJECTED, EXIT_USAGE, main
from amoeba.config.home import calls_log_dir, config_path, store_path
from amoeba.operations.caller import find_member
from amoeba.store.answer_values import DeclineReason
from amoeba.store.memberships import add_membership
from amoeba.store.models import MemberSettings, QuestionKey
from amoeba.store.programs import upsert_member, upsert_program
from amoeba.store.questions import NewQuestion, insert_question, settle_waiting
from amoeba.store.vocabulary import RulesFrom

AMOEBA = Path(sys.executable).with_name("amoeba")
RUN_TIMEOUT_SECONDS = 60
RUN = "demo-run"
PROJECT_ID: str = fixture_document(DEFAULT_WORKTREE)["id"]
PAUSE = poll_result(PAUSED_AGENT_QUESTION, RUN)
SYSTEM_PATH = "/usr/bin:/bin"
NOW = datetime(2026, 11, 10, 12, 0, tzinfo=UTC)


def _home(tmp_path: Path) -> Path:
    """A ``HOME`` holding the run file the real ``sq`` would have written."""
    home = tmp_path / "home"
    runs = home / ".config" / "squadron" / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    shutil.copy(SQUADRON_FIXTURES / RUN_FILE, runs / f"{RUN}.json")
    return home


def _write_config() -> None:
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(example_config_text(), encoding="utf-8")


def _fake_sq(tmp_path: Path, waits: dict[str, str]) -> FakeSq:
    return write_fake_sq(tmp_path / "bin", waits=waits, run_exit_code=0, run_stderr="")


def _run(
    tmp_path: Path, *arguments: str, with_sq: bool = True, as_json: bool = True
) -> subprocess.CompletedProcess[str]:
    """Run ``amoeba``; ``as_json`` adds ``-j`` after the command name."""
    if as_json and arguments and not arguments[0].startswith("-"):
        arguments = (arguments[0], "-j", *arguments[1:])
    bin_dir = tmp_path / "bin"
    write_fake_cf(bin_dir, DEFAULT_WORKTREE)
    if not with_sq:
        (bin_dir / "sq").unlink(missing_ok=True)
    environment = process_environment(
        os.environ,
        PATH=f"{bin_dir}{os.pathsep}{SYSTEM_PATH}",
        HOME=str(_home(tmp_path)),
        AMOEBA_HOME=os.environ["AMOEBA_HOME"],
    )
    child = contained_popen(
        [str(AMOEBA), *arguments],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=tmp_path,
        env=environment,
    )
    stdout, stderr = child.communicate(timeout=RUN_TIMEOUT_SECONDS)
    return subprocess.CompletedProcess(
        child.args, child.returncode, stdout.decode(), stderr.decode()
    )


def _result(completed: subprocess.CompletedProcess[str]) -> dict[str, Any]:
    document: dict[str, Any] = json.loads(completed.stdout)
    return document


def _seed_waiting_question() -> QuestionKey:
    assert PAUSE.checkpoint is not None
    key = QuestionKey(RUN, PAUSE.checkpoint.paused_at_text or "")
    with open_local_store(store_path()) as store, store.write() as transaction:
        upsert_program(
            transaction,
            program_id="demo",
            concept_member=None,
            concept_path=None,
            now=NOW,
        )
        upsert_member(
            transaction,
            settings=MemberSettings(
                project_id=PROJECT_ID,
                rules_paths=("CLAUDE.md",),
                authorize_allow=(),
                authorize_deny=(),
                rules_from=RulesFrom.NAMED,
            ),
            name=PROJECT_ID,
            now=NOW,
        )
        add_membership(transaction, PROJECT_ID, "demo", NOW)
        insert_question(
            transaction,
            NewQuestion(
                key=key,
                member_id=PROJECT_ID,
                question="What is the limit?",
                checkout="/tmp",
                slice_label="none",
                source_commit="abc",
                passages=None,
                answering_run_id="a-1",
                waiting_reason=None,
                waiting_detail=None,
            ),
            now=NOW,
        )
        settle_waiting(
            transaction,
            key,
            "a-1",
            reason=DeclineReason.CHECK_SAID_NO,
            detail="no",
            evidence=None,
            now=NOW,
        )
    return key


def test_handle_pause_skips_a_run_that_is_not_paused_with_exit_zero(
    tmp_path: Path,
) -> None:
    _write_config()
    _fake_sq(tmp_path, {RUN: COMPLETED})

    completed = _run(tmp_path, "handle-pause", RUN)

    assert completed.returncode == EXIT_OK, completed.stderr
    result = _result(completed)
    assert result["outcome"] == "skipped"
    assert result["skip_reason"] == "not_paused"


def test_handle_pause_prints_one_line_of_text_without_json(tmp_path: Path) -> None:
    _write_config()
    _fake_sq(tmp_path, {RUN: COMPLETED})

    completed = _run(tmp_path, "handle-pause", RUN, as_json=False)

    assert completed.returncode == EXIT_OK, completed.stderr
    assert completed.stdout.splitlines()[0].startswith("skipped: not_paused")
    assert len(completed.stdout.splitlines()) == 1


def test_answer_with_no_question_prints_text_without_json(tmp_path: Path) -> None:
    _write_config()
    _fake_sq(tmp_path, {})

    completed = _run(tmp_path, "answer", RUN, "--text", "Use 250.", as_json=False)

    assert completed.returncode == EXIT_REJECTED, completed.stderr
    assert completed.stdout.startswith(
        "rejected: no_such_question: no question for run"
    )


def test_handle_pause_registers_a_project_in_no_program(
    tmp_path: Path,
) -> None:
    _write_config()
    _fake_sq(tmp_path, {RUN: PAUSED_AGENT_QUESTION})

    completed = _run(tmp_path, "handle-pause", RUN)

    assert completed.returncode == EXIT_OK, completed.stderr
    # Past the membership check: the next check is what stops this call.
    assert _result(completed)["skip_reason"] == "wrong_checkout"
    with open_local_store(store_path()) as store, store.read() as transaction:
        assert find_member(transaction, fixture_document(DEFAULT_WORKTREE)["name"])


def test_an_operational_failure_exits_three_with_the_error_on_stderr(
    tmp_path: Path,
) -> None:
    _write_config()
    # No ``sq`` at all: Squadron cannot be asked, which is not "not mine".
    completed = _run(tmp_path, "handle-pause", RUN, with_sq=False)

    assert completed.returncode == EXIT_ERROR
    assert completed.stdout == ""
    assert completed.stderr.startswith("error: SquadronError: ")


def test_a_missing_config_exits_three_naming_the_file(tmp_path: Path) -> None:
    _fake_sq(tmp_path, {RUN: COMPLETED})

    completed = _run(tmp_path, "handle-pause", RUN)

    assert completed.returncode == EXIT_ERROR
    assert f"error: no config at {config_path()}; run `amoeba init`" in (
        completed.stderr
    )
    assert "ConfigError" not in completed.stderr


def test_answer_with_no_question_is_rejected_with_exit_one(tmp_path: Path) -> None:
    _write_config()
    _fake_sq(tmp_path, {})

    completed = _run(tmp_path, "answer", RUN, "--text", "Use 250.")

    assert completed.returncode == EXIT_REJECTED, completed.stderr
    result = _result(completed)
    assert result["outcome"] == "rejected"
    assert result["rejection"] == "no_such_question"
    assert "amoeba handle-pause" in result["problems"][0]


def test_answer_records_and_reports_the_resume_with_exit_zero(tmp_path: Path) -> None:
    _write_config()
    fake = _fake_sq(tmp_path, {RUN: PAUSED_AGENT_QUESTION})
    key = _seed_waiting_question()

    completed = _run(tmp_path, "answer", RUN, "--text", "Use 250 lines.")

    assert completed.returncode == EXIT_OK, completed.stderr
    result = _result(completed)
    assert result["outcome"] == "recorded"
    assert result["key"] == {"run_id": RUN, "paused_at": key.paused_at}
    # The fake ``sq run --resume`` exits at once and the run is still at the pause.
    assert result["resume"]["outcome"] == "refused"
    ((first, *_rest),) = fake.run_calls()
    assert first == "run"
    assert fake.run_calls()[0][1:3] == ["--resume", RUN]
    assert (
        fake.run_calls()[0][-1]
        == "You asked: What is the limit?\nAnswer: Use 250 lines."
    )


def test_answer_with_a_paused_at_names_the_pause(tmp_path: Path) -> None:
    _write_config()
    _fake_sq(tmp_path, {RUN: PAUSED_AGENT_QUESTION})
    key = _seed_waiting_question()

    completed = _run(
        tmp_path, "answer", RUN, "--paused-at", key.paused_at, "--text", "Use 250."
    )

    assert completed.returncode == EXIT_OK, completed.stderr
    assert _result(completed)["key"]["paused_at"] == key.paused_at


@pytest.mark.parametrize(
    "arguments",
    [("answer", RUN), ("handle-pause",), ("answer", "--text", "x"), ("no_such",)],
)
def test_a_usage_error_exits_two(tmp_path: Path, arguments: tuple[str, ...]) -> None:
    completed = _run(tmp_path, *arguments)

    assert completed.returncode == EXIT_USAGE
    assert completed.stdout == ""
    assert "Usage:" in completed.stderr


def test_help_prints_usage_for_both_commands(tmp_path: Path) -> None:
    for command in ("handle-pause", "answer"):
        completed = _run(tmp_path, command, "--help")

        assert completed.returncode == EXIT_OK
        assert completed.stdout.startswith("Usage: amoeba " + command)


def test_main_in_process_rejects_an_answer_with_no_question(
    capsys: pytest.CaptureFixture[str],
) -> None:
    _write_config()

    code = main(["answer", RUN, "--text", "Use 250.", "-j"])

    assert code == EXIT_REJECTED
    printed = json.loads(capsys.readouterr().out)
    assert printed["outcome"] == "rejected"
    assert printed["rejection"] == "no_such_question"


def test_main_in_process_exits_two_on_a_usage_error() -> None:
    with pytest.raises(SystemExit) as stopped:
        main(["answer", RUN])

    assert stopped.value.code == EXIT_USAGE


def _logged_lines() -> list[dict[str, Any]]:
    """Every calls-log line written so far, oldest first."""
    lines: list[dict[str, Any]] = []
    for path in sorted(calls_log_dir().glob("*.jsonl")):
        lines.extend(json.loads(line) for line in path.read_text("utf-8").splitlines())
    return lines


def test_a_skipped_call_adds_one_calls_log_line(tmp_path: Path) -> None:
    _write_config()
    _fake_sq(tmp_path, {RUN: COMPLETED})

    completed = _run(tmp_path, "handle-pause", RUN)

    (line,) = _logged_lines()
    assert line["run_id"] == RUN
    assert line["directory"] == str(tmp_path)
    assert (line["outcome"], line["reason"]) == ("skipped", "not_paused")
    assert _result(completed)["outcome"] == line["outcome"]


def test_a_handled_call_logs_the_outcome_it_printed(tmp_path: Path) -> None:
    _write_config()
    _seed_waiting_question()
    _fake_sq(tmp_path, {RUN: PAUSED_AGENT_QUESTION})

    completed = _run(tmp_path, "handle-pause", RUN)

    assert completed.returncode == EXIT_OK, completed.stderr
    printed = _result(completed)
    (line,) = _logged_lines()
    assert line["outcome"] == printed["outcome"]
    assert line["reason"] == (printed["skip_reason"] or printed["waiting_reason"])
    assert line["detail"] == printed["detail"]


def test_a_config_error_with_a_fresh_state_home_still_adds_a_line(
    tmp_path: Path,
) -> None:
    _fake_sq(tmp_path, {RUN: COMPLETED})
    assert not calls_log_dir().exists()

    completed = _run(tmp_path, "handle-pause", RUN)

    assert completed.returncode == EXIT_ERROR
    (line,) = _logged_lines()
    assert line["run_id"] == RUN
    assert line["error"] == "ConfigError"
    assert str(config_path()) in line["detail"]
    assert "outcome" not in line


def test_a_store_error_adds_one_line(tmp_path: Path) -> None:
    _write_config()
    _fake_sq(tmp_path, {RUN: COMPLETED})
    store_path().parent.mkdir(parents=True, exist_ok=True)
    store_path().write_bytes(b"this is not a sqlite database" * 100)

    completed = _run(tmp_path, "handle-pause", RUN)

    assert completed.returncode == EXIT_ERROR
    (line,) = _logged_lines()
    assert line["error"] == "StoreCorruptError"
    assert "error: StoreCorruptError" in completed.stderr


def test_a_failing_log_write_leaves_the_exit_code_and_result_unchanged(
    tmp_path: Path,
) -> None:
    _write_config()
    _fake_sq(tmp_path, {RUN: COMPLETED})
    calls_log_dir().parent.mkdir(parents=True, exist_ok=True)
    calls_log_dir().write_text("a file where the directory goes", encoding="utf-8")

    completed = _run(tmp_path, "handle-pause", RUN)

    assert completed.returncode == EXIT_OK
    assert _result(completed)["skip_reason"] == "not_paused"
    assert completed.stderr.count("calls log") == 1


def test_a_bad_state_home_goes_to_stderr_only(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv("AMOEBA_HOME", "relative/path")
    monkeypatch.chdir(tmp_path)

    code = main(["handle-pause", RUN, "-j"])

    assert code == EXIT_ERROR
    assert "AmoebaHomeError" in capsys.readouterr().err
    assert list(tmp_path.rglob("*.jsonl")) == []
