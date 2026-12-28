"""The user's fresh entries in a transcript: what ``record-said`` records (271, D2)."""

from __future__ import annotations

import io
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from transcript_entries import (
    CUT_MID_CHARACTER,
    CUT_SHORT_LINE,
    HOOK_FEEDBACK,
    PEER_MESSAGE,
    SUMMARY_RESTORE,
    TASK_NOTIFICATION,
    TOOL_RESULT,
    agent,
    newest_first,
    pm_harness_only,
    pm_image_only,
    pm_mid_turn,
    pm_prompt,
    stamp,
    write_transcript,
)

from amoeba.operations.pm_requests import (
    IMAGE_ONLY_WORDS,
    SCAN_MARGIN_SECONDS,
    UserEntry,
    fresh_user_entries,
    newest_lines,
)

NOW = datetime(2026, 12, 14, 13, 55, tzinfo=UTC)
SINCE = NOW - timedelta(seconds=10)


def _said(text: str) -> dict[str, Any]:
    return agent({"type": "text", "text": text})


def _fresh(*entries: dict[str, Any]) -> list[UserEntry]:
    return fresh_user_entries(newest_first(*entries), SINCE)


@pytest.mark.parametrize(
    ("entry", "words"),
    [
        (pm_prompt("merge it", "p1", NOW), "merge it"),
        (pm_mid_turn("and push", "p1", NOW), "and push"),
        (pm_prompt("<div>\n</div>\nfix this", "p1", NOW), None),
        (
            {**pm_image_only("p1"), "timestamp": stamp(NOW)},
            IMAGE_ONLY_WORDS,
        ),
        ({**pm_harness_only("p1"), "timestamp": stamp(NOW)}, None),
    ],
    ids=["typed", "mid_turn", "markup_only", "image_only", "harness_only"],
)
def test_one_message_of_each_kind(entry: dict[str, Any], words: str | None) -> None:
    assert [found.words for found in _fresh(entry)] == ([words] if words else [])


def test_a_slash_command_is_the_users() -> None:
    [found] = _fresh({**SUMMARY_RESTORE, "timestamp": stamp(NOW)})

    assert "/sq:summary" in found.words


def test_the_first_message_has_no_question() -> None:
    assert _fresh(pm_prompt("hello", "p1", NOW)) == [
        UserEntry("p1", "hello", None, NOW)
    ]


def test_two_messages_with_the_same_words_are_two_entries() -> None:
    found = _fresh(
        pm_prompt("yes", "p1", NOW - timedelta(seconds=2)),
        pm_prompt("yes", "p2", NOW),
    )

    assert [entry.entry_uuid for entry in found] == ["p1", "p2"]


def test_each_message_has_the_agents_words_before_it() -> None:
    found = _fresh(
        _said("Shall I merge?"),
        pm_prompt("yes", "p1", NOW - timedelta(seconds=2)),
        _said("Merged. Shall I push?"),
        TOOL_RESULT,
        pm_prompt("no", "p2", NOW),
    )

    assert [(entry.words, entry.question) for entry in found] == [
        ("yes", "Shall I merge?"),
        ("no", "Merged. Shall I push?"),
    ]


def test_messages_in_a_row_share_the_agents_words_before_them() -> None:
    found = _fresh(
        _said("Shall I merge?"),
        pm_prompt("yes", "p1", NOW - timedelta(seconds=2)),
        pm_prompt("and push", "p2", NOW),
    )

    assert [(entry.words, entry.question) for entry in found] == [
        ("yes", "Shall I merge?"),
        ("and push", "Shall I merge?"),
    ]


@pytest.mark.parametrize(
    "entry",
    [
        TASK_NOTIFICATION,
        HOOK_FEEDBACK,
        PEER_MESSAGE,
        TOOL_RESULT,
        {**pm_prompt("a subagent's", "s1"), "isSidechain": True},
    ],
    ids=["task_notice", "hook_feedback", "peer", "tool_result", "subagent"],
)
def test_what_is_not_the_users_is_not_returned(entry: dict[str, Any]) -> None:
    assert _fresh({**entry, "uuid": "x1", "timestamp": stamp(NOW)}) == []


def _reported(*entries: dict[str, Any]) -> tuple[list[UserEntry], int]:
    """The fresh entries, and how many of the user's were unreadable."""
    unreadable: list[None] = []
    found = fresh_user_entries(
        newest_first(*entries), SINCE, on_unreadable=lambda: unreadable.append(None)
    )
    return found, len(unreadable)


@pytest.mark.parametrize("missing", ["uuid", "timestamp"])
def test_an_entry_with_no_uuid_or_time_is_passed_over_and_reported(
    missing: str,
) -> None:
    entry = pm_prompt("go", "p1", NOW)
    del entry[missing]

    assert _reported(entry) == ([], 1)


def test_an_old_or_foreign_entry_with_no_uuid_is_not_reported() -> None:
    old = pm_prompt("earlier", "p1", NOW - timedelta(minutes=1))
    del old["uuid"]

    assert _reported(old, TOOL_RESULT) == ([], 0)


def test_a_cut_last_line_is_passed_over(tmp_path: Path) -> None:
    for tail in (CUT_SHORT_LINE, CUT_MID_CHARACTER):
        path = write_transcript(
            tmp_path / "s.jsonl", pm_prompt("go", "p1", NOW), tail=tail
        )

        found = fresh_user_entries(newest_lines(path), SINCE)

        assert [entry.words for entry in found] == ["go"]


def test_text_holding_u2028_is_read_whole(tmp_path: Path) -> None:
    path = write_transcript(tmp_path / "s.jsonl", pm_prompt("one two", "p1", NOW))

    [found] = fresh_user_entries(newest_lines(path), SINCE)

    assert found.words == "one two"


# --- how far back it reads ---------------------------------------------------------


def test_an_entry_just_before_the_time_is_left_out_and_one_at_it_is_not() -> None:
    found = _fresh(
        pm_prompt("early", "p1", SINCE - timedelta(milliseconds=1)),
        pm_prompt("on time", "p2", SINCE),
    )

    assert [entry.words for entry in found] == ["on time"]


def test_a_fresh_message_after_an_older_stamped_entry_is_found() -> None:
    older = {**TOOL_RESULT, "timestamp": stamp(SINCE - timedelta(seconds=30))}

    found = _fresh(
        pm_prompt("first", "p1", NOW),
        older,
        pm_prompt("second", "p2", NOW),
    )

    assert [entry.words for entry in found] == ["first", "second"]


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"one",
        b"one\n",
        b"\n\nthree\n",
        b"short\n" + b"x" * 100 + b"\nlast",
        "ab\nc———d\né\n".encode(),
        b"good\n\xff\xfe\nalso good",
    ],
)
@pytest.mark.parametrize("block_bytes", [1, 2, 3, 7, 64])
def test_newest_lines_are_the_files_lines_backwards(
    tmp_path: Path, content: bytes, block_bytes: int
) -> None:
    path = tmp_path / "s.jsonl"
    path.write_bytes(content)
    expected: list[str] = []
    for raw in content.split(b"\n"):
        try:
            expected.append(raw.decode("utf-8"))
        except UnicodeDecodeError:
            continue

    assert list(newest_lines(path, block_bytes)) == expected[::-1]


class _CountingFile(io.BytesIO):
    """A file that counts the bytes read from it."""

    def __init__(self, content: bytes) -> None:
        super().__init__(content)
        self.bytes_read = 0

    def read(self, size: int | None = -1) -> bytes:
        read = super().read(size)
        self.bytes_read += len(read)
        return read


def test_only_the_end_of_a_long_transcript_is_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    long_ago = NOW - timedelta(seconds=SCAN_MARGIN_SECONDS * 2)
    old: list[dict[str, Any]] = [
        pm_prompt(f"old message {number}", f"o{number}", long_ago)
        for number in range(500)
    ]
    path = write_transcript(
        tmp_path / "s.jsonl", *old, _said("Shall I?"), pm_prompt("yes", "p1", NOW)
    )
    size = path.stat().st_size
    opened = _CountingFile(path.read_bytes())

    def open_counted(*_args: object, **_kwargs: object) -> _CountingFile:
        return opened

    monkeypatch.setattr(Path, "open", open_counted)

    found = fresh_user_entries(newest_lines(path, block_bytes=1024), SINCE)

    assert found == [UserEntry("p1", "yes", "Shall I?", NOW)]
    assert 0 < opened.bytes_read < size / 10
