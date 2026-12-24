"""The day logs of the hook commands (slice 271)."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from amoeba.cli.day_log import (
    LOG_KEEP_DAYS,
    append_day_line,
    child_log_day_dir,
    prune_child_logs,
    recent_lines,
)
from amoeba.config.home import logs_dir

NAME = "said"
NOW = datetime(2026, 12, 14, 0, 30, tzinfo=UTC)


def _directory() -> Path:
    return logs_dir() / NAME


def test_a_line_is_appended_to_the_days_file_with_its_time() -> None:
    append_day_line(NAME, {"reason": "one"}, NOW)
    append_day_line(NAME, {"reason": "two"}, NOW + timedelta(seconds=1))

    lines = (_directory() / "2026-12-14.jsonl").read_text("utf-8").splitlines()

    assert [json.loads(line) for line in lines] == [
        {"at": NOW.isoformat(), "reason": "one"},
        {"at": (NOW + timedelta(seconds=1)).isoformat(), "reason": "two"},
    ]


def test_a_write_deletes_the_day_files_past_the_keep_time() -> None:
    append_day_line(NAME, {}, NOW - timedelta(days=LOG_KEEP_DAYS + 1))
    append_day_line(NAME, {}, NOW - timedelta(days=LOG_KEEP_DAYS))

    append_day_line(NAME, {}, NOW)

    assert sorted(path.name for path in _directory().iterdir()) == [
        "2026-11-14.jsonl",
        "2026-12-14.jsonl",
    ]


def test_recent_lines_span_two_days_oldest_first() -> None:
    yesterday = NOW - timedelta(hours=1)
    append_day_line(NAME, {"reason": "before"}, yesterday - timedelta(seconds=1))
    append_day_line(NAME, {"reason": "yesterday"}, yesterday)
    append_day_line(NAME, {"reason": "today"}, NOW)

    found = recent_lines(NAME, yesterday)

    assert [line["reason"] for line in found] == ["yesterday", "today"]


def test_no_directory_holds_no_lines() -> None:
    assert recent_lines(NAME, NOW) == []


def test_a_line_that_is_not_json_is_passed_over() -> None:
    append_day_line(NAME, {"reason": "whole"}, NOW)
    with (_directory() / "2026-12-14.jsonl").open("a", encoding="utf-8") as log:
        log.write('["not a record"]\n{"reason": "no time"}\n{"at": "2026-12-')

    assert [line["reason"] for line in recent_lines(NAME, NOW)] == ["whole"]


def _child_log(days_ago: int) -> Path:
    directory = child_log_day_dir(NAME, NOW - timedelta(days=days_ago))
    directory.mkdir(parents=True)
    (directory / "a.stdout.log").write_text("x", encoding="utf-8")
    return directory


def test_child_logs_older_than_the_keep_time_are_deleted_by_day() -> None:
    old = [_child_log(LOG_KEEP_DAYS + 1), _child_log(LOG_KEEP_DAYS + 40)]
    kept = [_child_log(LOG_KEEP_DAYS), _child_log(1), _child_log(0)]
    # `record-said` keeps its children's logs as files of `children` itself.
    file_beside = kept[0].parent / "20260101T000000Z-ab.stdout.log"
    file_beside.write_text("x", encoding="utf-8")

    prune_child_logs(NAME, NOW)

    assert [path.exists() for path in old] == [False, False]
    assert all((path / "a.stdout.log").exists() for path in kept)
    assert file_beside.exists()


def test_pruning_where_no_child_wrote_does_nothing() -> None:
    prune_child_logs(NAME, NOW)

    assert not _directory().exists()
