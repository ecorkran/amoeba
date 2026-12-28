"""Finding each logged hand-off in its transcript (slice 321, D3)."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from old_day_logs import LOGGED_CHARS, log_line, write_day_log
from transcript_entries import (
    TOOL_USE,
    agent_said,
    dialog_answer,
    dialog_question,
    pm_prompt,
    write_transcript,
)

from replay.records import HandOffRecord, LeftOut, Source
from replay.sources import (
    FoundHandOff,
    entry_id_of,
    find_hand_off,
    old_logs_directory,
    read_day_logs,
    read_transcripts,
)

from .invented import AT

QUESTION = "The parser is done. Shall I push?"


@pytest.fixture
def projects(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Where Claude Code keeps the transcripts of one directory's sessions."""
    monkeypatch.setenv("HOME", str(tmp_path))
    folder = tmp_path / ".claude" / "projects" / "-repo"
    folder.mkdir(parents=True)
    return folder


def _record(message: str = QUESTION, at: datetime = AT) -> HandOffRecord:
    fields = log_line("s1", at, "/repo", message)
    return HandOffRecord(
        source=Source.LOG,
        session="s1",
        at=at,
        cwd="/repo",
        message=fields["message"],
        fields=fields,
    )


def _find(record: HandOffRecord) -> FoundHandOff | LeftOut:
    return find_hand_off(record, read_transcripts(record.session))


def _found(record: HandOffRecord) -> FoundHandOff:
    found = _find(record)
    assert isinstance(found, FoundHandOff)
    return found


def _later(minutes: float) -> datetime:
    return AT + timedelta(minutes=minutes)


def _turn(number: int, words: str = QUESTION) -> list[dict[str, Any]]:
    """A message of the user's and the agent's closing one, five seconds before the
    log line of ``AT`` plus ``number`` minutes."""
    ended = _later(number) - timedelta(seconds=5)
    return [
        pm_prompt(f"Do step {number}.", f"p{number}", ended - timedelta(seconds=20)),
        agent_said(words, f"a{number}", ended),
    ]


def test_the_day_logs_are_read_with_every_field() -> None:
    directory = old_logs_directory()
    old = log_line("s1", AT - timedelta(days=1), "/repo", "Shall I?", before_said=True)
    new = log_line("s2", AT, "/repo", "Shall I?", said=12)
    write_day_log(directory, new, tail='{"at": "2026-12')
    write_day_log(directory, old)
    (directory / "notes.jsonl").write_text("{}\n")

    first, second = read_day_logs()

    assert (first.day, second.day) == (date(2026, 12, 13), date(2026, 12, 14))
    assert (first.unreadable, second.unreadable) == (0, 1)
    assert first.records[0].fields == old
    assert (second.records[0].fields, second.records[0].at) == (new, AT)


def test_no_directory_of_day_logs_is_no_logs() -> None:
    assert read_day_logs() == []


def test_an_id_is_the_same_each_time_and_differs_by_what_was_recorded() -> None:
    record = _record()

    assert entry_id_of(record) == entry_id_of(_record())
    others = [_record("Shall I merge?"), _record(at=_later(1))]
    assert len({entry_id_of(one) for one in (record, *others)}) == 3


def test_the_message_what_came_before_and_the_reply(projects: Path) -> None:
    write_transcript(
        projects / "s1.jsonl",
        *_turn(0),
        pm_prompt("Yes, push.", "p9", _later(9)),
        agent_said("Pushed.", "a9", _later(10)),
        *(pm_prompt(f"Next {n}.", f"n{n}", _later(20 + n)) for n in range(4)),
    )

    found = _found(_record())

    assert found.message == QUESTION
    assert len(found.before) == 1
    assert "Do step 0." in found.before[0]
    assert [reply.words for reply in found.replies] == [
        "Yes, push.",
        "Next 0.",
        "Next 1.",
    ]
    assert (found.replies[0].question, found.replies[0].written_at) == (
        QUESTION,
        _later(9),
    )


def test_the_same_text_twice_is_told_apart_by_its_time(projects: Path) -> None:
    write_transcript(projects / "s1.jsonl", *_turn(0), *_turn(3))

    first, second = _found(_record()), _found(_record(at=_later(3)))

    assert (len(first.before), len(second.before)) == (1, 3)
    assert [reply.words for reply in first.replies] == ["Do step 3."]
    assert second.replies == ()


def test_a_long_message_is_found_by_its_start_and_kept_whole(projects: Path) -> None:
    # The cut falls inside a run of spaces, as it did in real lines.
    whole = "x" * (LOGGED_CHARS - 2) + "    then the question?"
    write_transcript(projects / "s1.jsonl", *_turn(0, whole))

    assert _found(_record(whole)).message == whole


def test_a_cut_line_in_the_middle_is_passed_over(projects: Path) -> None:
    path = write_transcript(projects / "s1.jsonl", *_turn(0), TOOL_USE)
    first, *rest = path.read_bytes().split(b"\n")
    path.write_bytes(b"\n".join([first, rest[0][:40], *rest]))

    found = _found(_record())

    assert found.message == QUESTION
    assert len(found.before) == 2


def test_a_reply_that_is_only_a_choice_in_a_dialog(projects: Path) -> None:
    question = dialog_question("Which way?", ("Merge", "Merges it."), ("Stop", "Ends."))
    write_transcript(
        projects / "s1.jsonl",
        *_turn(0),
        dialog_answer([question], {"Which way?": "Merge"}, "d1", _later(2)),
    )

    [reply] = _found(_record()).replies

    assert reply.words == "Merge"
    assert reply.question is not None and "Which way?" in reply.question


@pytest.mark.parametrize(
    "ended",
    [AT - timedelta(minutes=6), AT + timedelta(seconds=1)],
    ids=["too_old", "later"],
)
def test_a_message_of_another_time_does_not_match(
    projects: Path, ended: datetime
) -> None:
    write_transcript(projects / "s1.jsonl", agent_said(QUESTION, "a1", ended))

    assert _find(_record()) is LeftOut.NO_CLOSING_MESSAGE


def test_no_message_with_that_start(projects: Path) -> None:
    write_transcript(projects / "s1.jsonl", *_turn(0, "All done."))

    assert _find(_record()) is LeftOut.NO_CLOSING_MESSAGE


def test_no_transcript(projects: Path) -> None:
    assert _find(_record()) is LeftOut.NO_TRANSCRIPT


def test_a_session_that_is_no_id_is_never_a_path(projects: Path) -> None:
    write_transcript(projects.parent.parent / "s1.jsonl", *_turn(0))

    assert read_transcripts("../s1") == []


def test_a_session_in_two_folders_is_looked_for_in_both(projects: Path) -> None:
    other = projects.parent / "-other"
    other.mkdir()
    write_transcript(projects / "s1.jsonl", *_turn(3))
    write_transcript(other / "s1.jsonl", *_turn(0))

    assert _found(_record()).message == QUESTION
