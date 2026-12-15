"""The child of ``record-said``: what it records from a transcript (271, D2)."""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from cf_fixtures import (
    DEFAULT_WORKTREE,
    OUTSIDE_ANY_PROJECT,
    fake_cf_run,
    fixture_document,
)
from transcript_entries import (
    PEER_MESSAGE,
    TASK_NOTIFICATION,
    TEXT,
    pm_prompt,
    stamp,
    write_transcript,
)

from amoeba.cli.record_said_command import FRESH_SECONDS, run_record_said
from amoeba.config.home import config_path
from amoeba.operations.here import CfRun
from amoeba.operations.said_models import (
    SAID_QUESTION_MAX_CHARS,
    SAID_TEXT_MAX_CHARS,
)
from cli.record_said_support import (
    CF,
    MARKER,
    SESSION,
    FakeClock,
    failures,
    records,
    write_config,
)

STAND_IN_FEEDBACK = {
    "type": "user",
    "isMeta": True,
    "message": {"role": "user", "content": "Stop hook feedback: Stand-in: merge it."},
}


@pytest.fixture(autouse=True)
def _config() -> None:
    write_config()


def _child(
    clock: FakeClock,
    transcript: Path,
    directory: Path,
    cf_run: CfRun = CF,
) -> None:
    code = run_record_said(
        SESSION,
        str(transcript),
        str(directory),
        cf_run=cf_run,
        waiting=clock.waiting(),
    )
    assert code == 0


def test_a_message_is_recorded_with_its_question_project_and_directory(
    tmp_path: Path,
) -> None:
    clock = FakeClock()
    path = write_transcript(
        tmp_path / "s.jsonl", TEXT, pm_prompt("merge it", "p1", clock.now)
    )

    _child(clock, path, tmp_path)

    [record] = records()
    assert (record.text, record.question, record.entry_uuid) == (
        "merge it",
        "Here is the answer.",
        "p1",
    )
    assert record.directory == str(tmp_path)
    assert record.project_id == fixture_document(DEFAULT_WORKTREE)["id"]
    assert (record.text_cut, record.question_cut) == (False, False)
    assert failures() == []


def test_a_transcript_that_appears_during_the_wait_is_read(tmp_path: Path) -> None:
    clock = FakeClock()
    path = tmp_path / "s.jsonl"
    entry = pm_prompt("first message", "p1", clock.now)
    clock.on_sleep.append(lambda: write_transcript(path, entry))

    _child(clock, path, tmp_path)

    assert [record.text for record in records()] == ["first message"]
    assert failures() == []


def test_two_messages_two_seconds_apart_have_two_numbers(tmp_path: Path) -> None:
    clock = FakeClock()
    path = write_transcript(
        tmp_path / "s.jsonl",
        pm_prompt("yes", "p1", clock.now - timedelta(seconds=2)),
        pm_prompt("yes", "p2", clock.now),
    )

    _child(clock, path, tmp_path)

    first, second = records()
    assert first.id != second.id


def test_long_words_and_question_are_cut_and_say_so(tmp_path: Path) -> None:
    clock = FakeClock()
    words = "a" * SAID_TEXT_MAX_CHARS + "z"
    asked = "z" + "q" * SAID_QUESTION_MAX_CHARS
    question = {
        **TEXT,
        "message": {"content": [{"type": "text", "text": asked}]},
    }
    path = write_transcript(
        tmp_path / "s.jsonl", question, pm_prompt(words, "p1", clock.now)
    )

    _child(clock, path, tmp_path)

    [record] = records()
    assert (record.text, record.text_cut) == ("a" * SAID_TEXT_MAX_CHARS, True)
    assert (record.question, record.question_cut) == (
        "q" * SAID_QUESTION_MAX_CHARS,
        True,
    )


def test_an_old_entry_is_not_sent(tmp_path: Path) -> None:
    clock = FakeClock()
    old = clock.now - timedelta(seconds=FRESH_SECONDS + 1)
    path = write_transcript(tmp_path / "s.jsonl", pm_prompt("earlier", "p1", old))

    _child(clock, path, tmp_path)

    assert records() == []
    assert failures() == []


def test_a_message_that_cannot_be_read_is_one_line_without_its_words(
    tmp_path: Path,
) -> None:
    clock = FakeClock()
    unreadable = {**pm_prompt(MARKER, "p1", clock.now), "timestamp": "today"}
    path = write_transcript(
        tmp_path / "s.jsonl", unreadable, pm_prompt("go", "p2", clock.now)
    )

    _child(clock, path, tmp_path)

    assert [record.text for record in records()] == ["go"]
    [line] = failures()
    assert line["session"] == SESSION
    assert "could not be read" in line["reason"]
    assert MARKER not in json.dumps(line)


def test_a_directory_in_no_project_is_recorded_with_none(tmp_path: Path) -> None:
    clock = FakeClock()
    path = write_transcript(tmp_path / "s.jsonl", pm_prompt("go", "p1", clock.now))

    _child(clock, path, tmp_path, fake_cf_run(OUTSIDE_ANY_PROJECT))

    [record] = records()
    assert record.project_id is None


def test_a_message_whose_own_child_failed_is_recorded_by_the_next(
    tmp_path: Path,
) -> None:
    clock = FakeClock()
    path = write_transcript(tmp_path / "s.jsonl", pm_prompt("A", "p1", clock.now))
    config_path().unlink()
    _child(clock, path, tmp_path)
    assert records() == []
    assert len(failures()) == 1

    write_config()
    later = clock.now + timedelta(seconds=2)
    write_transcript(
        path,
        pm_prompt("A", "p1", clock.now),
        pm_prompt("B", "p2", later),
    )
    _child(FakeClock(now=later), path, tmp_path)

    assert [record.text for record in records()] == ["A", "B"]
    assert len(failures()) == 1


@pytest.mark.parametrize(
    "entry",
    [TASK_NOTIFICATION, STAND_IN_FEEDBACK, PEER_MESSAGE],
    ids=["task_notice", "stand_in", "peer"],
)
def test_an_entry_that_is_not_the_users_makes_no_record_and_no_line(
    tmp_path: Path, entry: dict[str, Any]
) -> None:
    clock = FakeClock()
    path = write_transcript(
        tmp_path / "s.jsonl",
        {**entry, "uuid": "x1", "timestamp": stamp(clock.now)},
    )

    _child(clock, path, tmp_path)

    assert records() == []
    assert failures() == []


def test_a_cf_failure_is_one_line_without_the_words(tmp_path: Path) -> None:
    clock = FakeClock()
    path = write_transcript(tmp_path / "s.jsonl", pm_prompt(MARKER, "p1", clock.now))

    _child(clock, path, tmp_path, fake_cf_run(None))

    assert records() == []
    [line] = failures()
    assert line["session"] == SESSION
    assert "ContextForgeError" in line["reason"]
    assert MARKER not in json.dumps(line)


def test_an_unexpected_failure_logs_its_class_name_alone(tmp_path: Path) -> None:
    clock = FakeClock()
    path = write_transcript(tmp_path / "s.jsonl", pm_prompt("go", "p1", clock.now))

    def broken(*_args: object, **_kwargs: object) -> Any:
        raise RuntimeError(MARKER)

    _child(clock, path, tmp_path, broken)

    [line] = failures()
    assert line["reason"] == "RuntimeError"
