"""``amoeba status`` warns when ``record-said`` failed in the last 24 hours (271)."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta

import pytest

from amoeba.cli.commands import warn_unrecorded_said
from amoeba.cli.day_log import append_day_line
from amoeba.cli.exit_codes import EXIT_OK
from amoeba.cli.main import main
from amoeba.cli.record_said_command import SAID_LOG_NAME
from amoeba.config.home import logs_dir


def _failed(reason: str, *, hours_ago: float) -> None:
    when = datetime.now(UTC) - timedelta(hours=hours_ago)
    append_day_line(SAID_LOG_NAME, {"session": "s", "reason": reason}, when)


def test_the_warning_gives_the_count_the_latest_reason_and_the_log(
    capsys: pytest.CaptureFixture[str],
) -> None:
    _failed("the older reason", hours_ago=2)
    _failed("the newest\nreason", hours_ago=1)

    warn_unrecorded_said()

    said = capsys.readouterr()
    assert said.out == ""
    assert said.err.count("\n") == 1
    assert "failed 2 time(s) in the last 24 hours" in said.err
    assert "the newest reason" in said.err
    assert "the older reason" not in said.err
    assert str(logs_dir() / SAID_LOG_NAME) in said.err


def test_a_failure_25_hours_old_is_not_warned_about(
    capsys: pytest.CaptureFixture[str],
) -> None:
    _failed("yesterday's reason", hours_ago=25)

    warn_unrecorded_said()

    assert capsys.readouterr().err == ""


def test_no_log_directory_gives_no_warning(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert not (logs_dir() / SAID_LOG_NAME).exists()

    warn_unrecorded_said()

    assert capsys.readouterr().err == ""


def test_status_with_json_warns_on_stderr_alone(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["init"]) == EXIT_OK
    capsys.readouterr()
    _failed("no cf here", hours_ago=1)

    assert main(["status", "-j"]) == EXIT_OK

    said = capsys.readouterr()
    assert "record-said failed 1 time(s)" in said.err
    assert "record-said" not in said.out
    json.loads(said.out)
