"""The ``report`` log's bounds, and what ``amoeba status`` says of it (381, D3)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from cf_fixtures import DEFAULT_WORKTREE, fake_cf_run

from amoeba.cli.commands import warn_failed_reports
from amoeba.cli.day_log import LOG_KEEP_DAYS, append_day_line, child_log_day_dir
from amoeba.cli.report_turn_command import REPORT_LOG_NAME, Sending, run_report_turn
from amoeba.config.home import logs_dir
from cli.report_turn_support import captured, give_report, joined_hub, run_hook


def _send_one(monkeypatch: pytest.MonkeyPatch) -> None:
    give_report(monkeypatch)
    code = run_report_turn(
        send=True,
        cf_run=fake_cf_run(DEFAULT_WORKTREE),
        sending=Sending(sleep=lambda _seconds: None),
    )
    assert code == 0


def test_a_report_a_stopped_hub_did_not_get_is_warned_about_once(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    with joined_hub(tmp_path) as hub:
        hub.stop()
        _send_one(monkeypatch)
        _send_one(monkeypatch)

    warn_failed_reports()

    said = capsys.readouterr()
    assert said.out == ""
    assert said.err.count("\n") == 1
    assert "report-turn failed 2 time(s) in the last 24 hours" in said.err
    assert "HubUnreachableError" in said.err
    assert str(logs_dir() / REPORT_LOG_NAME) in said.err


def test_a_member_with_no_session_is_not_warned_about(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    with joined_hub(tmp_path):
        _send_one(monkeypatch)

    warn_failed_reports()

    assert capsys.readouterr().err == ""


def test_a_failure_25_hours_old_is_not_warned_about(
    capsys: pytest.CaptureFixture[str],
) -> None:
    when = datetime.now(UTC) - timedelta(hours=25)
    line = {"session": "s", "outcome": "failed", "reason": "yesterday's"}
    append_day_line(REPORT_LOG_NAME, line, when)

    warn_failed_reports()

    assert capsys.readouterr().err == ""


def test_the_hook_deletes_old_child_logs_before_it_starts_a_child(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = datetime.now(UTC)
    old = child_log_day_dir(REPORT_LOG_NAME, now - timedelta(days=LOG_KEEP_DAYS + 1))
    old.mkdir(parents=True)

    code, spawned = run_hook(monkeypatch, captured("user_prompt_submit", tmp_path))

    assert (code, len(spawned.calls)) == (0, 1)
    assert not old.exists()
