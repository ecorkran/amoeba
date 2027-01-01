"""What the user wrote to a carrying session since the last look at its mandate (slice
325, D8): the entries of the transcript after the one that look saw, and the records
from the page that the hub gave. Pure: the lines and the records come in.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from heapq import merge

from amoeba.operations.check_input import (
    TypedWords,
    shown_text,
    within_bound,
    words_on_page,
)
from amoeba.operations.pm_requests import (
    EVER,
    UserEntry,
    fresh_user_entries,
    session_entries,
)
from amoeba.operations.said_models import SAID_QUESTION_MAX_CHARS
from amoeba.operations.steps.models_mandates import CarriedMandate, WordsSeen


@dataclass(frozen=True)
class WordsSince:
    """What they wrote, and where the next look begins once it was read."""

    #: Oldest first. The first of them is ``cut`` when some before it are left out, so
    #: that nobody takes them for all that was written.
    typed: tuple[TypedWords, ...]
    seen: WordsSeen
    #: Whether an entry of theirs is there of which neither the time nor the id is
    #: known, and nothing else: they wrote, and it cannot be told what.
    unreadable: bool


def words_since(newest_first: Iterable[str], carried: CarriedMandate) -> WordsSince:
    """What they wrote after ``carried.read``. ``newest_first`` are the transcript's
    lines; it is read only as far back as that."""
    entries, passed_over = _entries_after(newest_first, carried.read.entry)
    page = carried.page_words
    every = tuple(
        merge(
            map(_typed, entries),
            map(words_on_page, reversed(page)),
            key=lambda words: words.written_at,
        )
    )
    shown = within_bound(every)
    left_out = passed_over or carried.page_words_left_out or len(shown) < len(every)
    if left_out and shown:
        shown = (replace(shown[0], cut=True), *shown[1:])
    return WordsSince(
        typed=shown,
        seen=WordsSeen(
            entry=entries[-1].entry_uuid if entries else carried.read.entry,
            page_said=max(
                (words.record.id for words in page), default=carried.read.page_said
            ),
        ),
        unreadable=left_out and not shown,
    )


def wrote_since(newest_first: Iterable[str], entry: str | None) -> bool:
    """Whether the transcript has something of theirs after ``entry``."""
    entries, passed_over = _entries_after(newest_first, entry)
    return bool(entries) or passed_over


def _entries_after(
    newest_first: Iterable[str], entry: str | None
) -> tuple[list[UserEntry], bool]:
    """Their entries after ``entry``, oldest first, and whether one with no id or time
    was passed over. All of them when ``entry`` is none, or is not there."""
    passed_over: list[None] = []
    entries = fresh_user_entries(
        _lines_after(newest_first, entry),
        EVER,
        on_unreadable=lambda: passed_over.append(None),
    )
    return entries, bool(passed_over)


def _lines_after(newest_first: Iterable[str], entry: str | None) -> Iterator[str]:
    for line in newest_first:
        # An entry names the one before it too, so what holds the id is looked into.
        if entry is not None and entry in line:
            if any(one.get("uuid") == entry for one in session_entries([line])):
                return
        yield line


def _typed(entry: UserEntry) -> TypedWords:
    text, cut = shown_text(entry.words)
    question = entry.question
    return TypedWords(
        number=None,
        written_at=entry.written_at,
        text=text,
        question=None if question is None else question[-SAID_QUESTION_MAX_CHARS:],
        cut=cut,
    )
