"""What the check of a decision is shown (slice 323, D2). Pure: the hook reads the files
and the transcript, the replay reads what was known then, and both pass in what they
read."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import datetime
from heapq import merge
from typing import Final

from amoeba.operations.pm_requests import EVER, fresh_user_entries
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.shown_mandate import ShownMandate
from amoeba.operations.steps.models_said import PageWordsView

#: The most characters of rules the check is shown. Above it none is, and none grants.
MAIN_RULES_MAX_CHARS: Final = 60_000
#: The most characters of the user's words, with the agent's texts before them. Above
#: it the oldest are left out, and then nothing grants.
WORDS_MAX_CHARS: Final = 60_000
#: The most characters of one message, so that a long one leaves room for those before
#: it. Of a longer one the start and the end are shown, and then nothing grants.
TYPED_MESSAGE_MAX_CHARS: Final = 20_000
_LEFT_OUT: Final = "\n[the middle of this message is left out]\n"


@dataclass(frozen=True)
class RuleFile:
    """A rules file as committed."""

    #: From the repo's root.
    path: str
    text: str
    #: ``text`` without the passages that a file before it has too.
    shown: str


@dataclass(frozen=True)
class MainRules:
    """The rules files of a session's directory as committed on the main branch. Only
    these can grant anything."""

    files: tuple[RuleFile, ...] = ()
    #: The branch as a person writes it, and the commit that was read; both null when
    #: there is no file.
    branch: str | None = None
    commit: str | None = None
    #: Why there is no file, in words; null when there is one.
    why_none: str | None = None

    @classmethod
    def none(cls, why: str) -> MainRules:
        return cls(why_none=why)


@dataclass(frozen=True)
class TypedWords:
    """One message or dialog answer of the user's in the session, or what they wrote to
    it on Amoeba's page (324, D6)."""

    #: Its record's number. Without one it can stop an action and grant none: so it is
    #: with no record, and for a message from the page.
    number: int | None
    written_at: datetime
    #: Whole up to ``TYPED_MESSAGE_MAX_CHARS``. From a record alone, cut as that is.
    text: str
    #: The agent's text it answered, as recorded, or the question that the page showed
    #: with it; null when there was none, and for words with no record.
    question: str | None
    #: Whether the user wrote more than ``text`` has. A stop may be in the rest.
    cut: bool

    @property
    def length(self) -> int:
        return len(self.text) + len(self.question or "")


@dataclass(frozen=True)
class CheckInput:
    """What the check is shown beside the decision, the standing answers and the
    look-ups, which come with the judge."""

    #: Oldest first.
    words: tuple[TypedWords, ...]
    #: Whether words of the user's are missing in ``words``. One of them may be a stop,
    #: so no guarded action has a grant then.
    words_left_out: bool
    #: The records whose numbers ``words`` has.
    records: tuple[SaidRecordView, ...]
    rules: MainRules
    #: The repo's root; null for a directory in no repo.
    root: str | None
    #: Null for a session that carries on with nothing.
    mandate: ShownMandate | None = None


def check_input(
    newest_first: Iterable[str],
    records: Sequence[SaidRecordView],
    *,
    rules: MainRules,
    root: str | None,
    page_words: Sequence[PageWordsView] = (),
    page_words_left_out: bool = False,
    mandate: ShownMandate | None = None,
) -> CheckInput:
    """The input for a session with these transcript lines and newest ``records``, and
    with what the user wrote to it on Amoeba's page, newest first."""
    typed, passed_over = typed_words(newest_first, records)
    words = merge(typed, map(words_on_page, reversed(page_words)), key=_written_at)
    answers = [each.record for each in page_words if each.case is not None]
    return bounded_input(
        tuple(words),
        (*records, *answers),
        left_out=passed_over or page_words_left_out,
        rules=rules,
        root=root,
        mandate=mandate,
    )


def words_on_page(words: PageWordsView) -> TypedWords:
    """What the user wrote on Amoeba's page, as the check is shown it: an
    answer to a case with its number, which can grant; a message without."""
    record = words.record
    return TypedWords(
        None if words.case is None else record.id,
        record.written_at,
        record.text,
        record.question,
        cut=record.text_cut,
    )


def _written_at(words: TypedWords) -> datetime:
    return words.written_at


def bounded_input(
    words: tuple[TypedWords, ...],
    records: Sequence[SaidRecordView],
    *,
    left_out: bool,
    rules: MainRules,
    root: str | None,
    mandate: ShownMandate | None = None,
) -> CheckInput:
    """The input for a session with these ``words``, the oldest first, as many of the
    newest as fit. ``left_out`` says that some are missing already; the rest of a text
    that was cut is missing too."""
    shown = within_bound(words)
    numbers = {each.number for each in shown}
    return CheckInput(
        words=shown,
        words_left_out=(
            left_out or len(shown) < len(words) or any(each.cut for each in shown)
        ),
        records=tuple(record for record in records if record.id in numbers),
        rules=rules,
        root=root,
        mandate=mandate,
    )


def typed_words(
    newest_first: Iterable[str], records: Sequence[SaidRecordView]
) -> tuple[tuple[TypedWords, ...], bool]:
    """Everything the user typed or chose in the session, oldest first, and whether an
    entry of theirs with no id or time was passed over."""
    passed_over: list[None] = []
    by_entry = {record.entry_uuid: record for record in records}
    words: list[TypedWords] = []
    for entry in fresh_user_entries(
        newest_first, EVER, on_unreadable=lambda: passed_over.append(None)
    ):
        record = by_entry.get(entry.entry_uuid)
        text, cut = shown_text(entry.words)
        words.append(
            TypedWords(
                None,
                entry.written_at,
                text,
                question=None,
                cut=cut,
            )
            if record is None
            else TypedWords(
                record.id,
                entry.written_at,
                # The transcript has the rest of a text that the record cut.
                text if record.text_cut else record.text,
                record.question,
                cut=cut,
            )
        )
    return tuple(words), bool(passed_over)


def shown_text(words: str) -> tuple[str, bool]:
    """``words`` as the check sees them, and whether some are left out."""
    if len(words) <= TYPED_MESSAGE_MAX_CHARS:
        return words, False
    half = TYPED_MESSAGE_MAX_CHARS // 2
    return f"{words[:half]}{_LEFT_OUT}{words[-half:]}", True


def within_bound(words: tuple[TypedWords, ...]) -> tuple[TypedWords, ...]:
    """The newest of ``words`` that fit the bound together, the oldest left out."""
    left = WORDS_MAX_CHARS
    for index in reversed(range(len(words))):
        left -= words[index].length
        if left < 0:
            return words[index + 1 :]
    return words
