"""What was known at a past hand-off: the rules, the memory, the standing answers and
the user's words of that time (slice 321, D3)."""

from __future__ import annotations

import json
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from functools import cached_property
from pathlib import Path
from typing import Final

from pydantic import BaseModel, ConfigDict, ValidationError

from amoeba.operations.judge_input import JudgeInput, judge_input
from amoeba.operations.pm_requests import (
    ENTRY_ATTACHMENT,
    EVER,
    UserEntry,
    fresh_user_entries,
    session_entries,
)
from amoeba.operations.said_models import (
    SAID_LIST_LIMIT,
    SAID_QUESTION_MAX_CHARS,
    SAID_TEXT_MAX_CHARS,
    SaidRecordView,
)
from amoeba.operations.stand_in import StandingAnswer
from amoeba.operations.stand_in_files import FileReader, memory_text, rules_text
from amoeba.store.vocabulary import SaidSource, StandingReach
from replay.installed import Installed, Member, StandingGiven
from replay.past_repo import file_at, holds
from replay.records import HandOffRecord, RepoThen
from replay.sources import FoundHandOff

_ATTACHMENT_INSTRUCTIONS: Final = "instructions"
#: In the line of every ``instructions`` entry, in any spacing: only such a line is
#: parsed.
_INSTRUCTIONS_MARK: Final = json.dumps(_ATTACHMENT_INSTRUCTIONS)
#: A made record's machine: no real one has this name.
_REPLAY_MACHINE: Final = "replay"


@dataclass(frozen=True)
class Known:
    """What an entry holds of the time before its hand-off."""

    judge: JudgeInput
    #: Every message and dialog answer of the user's, oldest first.
    said: tuple[SaidRecordView, ...]
    main_rules: str | None
    files_unknown: tuple[str, ...]


def known_then(
    record: HandOffRecord, found: FoundHandOff, repo: RepoThen | None, now: Installed
) -> Known:
    """What was known at ``record``'s hand-off, from its transcript, its repo and what
    the installed Amoeba says now.

    Raises:
        GitFailed: Git failed or took too long.
    """
    cwd = Path(record.cwd)
    member = member_of(cwd, repo, now.machine, now.members)
    said = said_records(
        fresh_user_entries(found.before, EVER),
        record,
        None if member is None else member.project_id,
    )
    files = FilesThen(record.at, found.before, repo)
    judge = judge_input(
        found.before,
        found.message,
        record.cwd,
        standing=standing_then(now.standing, member, record.at),
        said=said[: -SAID_LIST_LIMIT - 1 : -1],  # the newest, newest first
        rules=rules_text(cwd, files.read),
        memory=memory_text(cwd, files.read),
        repos=(),
    )
    return Known(
        judge=judge,
        said=said,
        main_rules=None if repo is None else main_rules(cwd, repo, files.read),
        files_unknown=tuple(files.unknown),
    )


# --- rules and memory files -------------------------------------------------------


class _File(BaseModel):
    model_config = ConfigDict(extra="ignore")

    path: str
    content: str


class _Instructions(BaseModel):
    """An ``instructions`` entry's attachment, by what this needs of it."""

    model_config = ConfigDict(extra="ignore")

    files: list[_File]


def given_files(newest_first: Iterable[str]) -> dict[str, str]:
    """Each file that Claude Code gave the session, by path, as last given."""
    found: dict[str, str] = {}
    marked = (line for line in newest_first if _INSTRUCTIONS_MARK in line)
    for entry in session_entries(marked):
        attachment = entry.get("attachment")
        if entry.get("type") != ENTRY_ATTACHMENT or not isinstance(attachment, dict):
            continue
        try:
            given = _Instructions.model_validate(attachment)
        except ValidationError:
            continue  # another kind of attachment: the format has no contract
        for file in given.files:
            found.setdefault(file.path, file.content)
    return found


@dataclass
class FilesThen:
    """Reads a rules or memory file as it stood at a hand-off; ``read`` is a
    ``FileReader``."""

    when: datetime
    #: The transcript's lines before the closing message, newest first.
    before: Sequence[str]
    repo: RepoThen | None
    #: The files there are now whose text of then is not known.
    unknown: list[str] = field(default_factory=list[str])
    _read: dict[Path, str | None] = field(default_factory=dict[Path, str | None])

    @cached_property
    def _given(self) -> dict[str, str]:
        return given_files(self.before)

    def read(self, path: Path) -> str | None:
        """The text of then, found once: as the commit had it, else as it is on the
        disk when it has not changed since, else as the session was last given it.

        Raises:
            GitFailed: Git failed or took too long.
        """
        if path not in self._read:
            self._read[path] = self._text(path)
        return self._read[path]

    def _text(self, path: Path) -> str | None:
        if self.repo is not None:
            tracked = file_at(self.repo, self.repo.commit, path)
            if tracked is not None:
                return tracked
        if not path.is_file():
            return self._given.get(str(path))
        text = self._unchanged(path)
        if text is None:
            text = self._given.get(str(path))
        if text is None:
            self.unknown.append(str(path))
        return text

    def _unchanged(self, path: Path) -> str | None:
        if path.stat().st_mtime >= self.when.timestamp():
            return None
        try:
            return path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return None  # the hook would have failed on it: named as unknown


def main_rules(cwd: Path, repo: RepoThen, then: FileReader) -> str | None:
    """The repo's rules files as its main branch had them, empty when it had none;
    ``None`` when they are those the session had by ``then``, or no main branch is
    known.

    Raises:
        GitFailed: Git failed or took too long.
    """
    if repo.main_ref is None:
        return None
    on_main = repo.refs[repo.main_ref]
    had = rules_text(cwd, lambda path: then(path) if holds(repo, path) else None)
    text = rules_text(cwd, lambda path: file_at(repo, on_main, path))
    return None if text == had else text


# --- standing answers -------------------------------------------------------------


def member_of(
    directory: Path, repo: RepoThen | None, machine: str, members: Iterable[Member]
) -> Member | None:
    """The member whose checkout on this machine holds ``directory``: the deepest one,
    or for a linked worktree the one that holds its main checkout."""
    checkouts = [
        (Path(checkout.path), member)
        for member in members
        for checkout in member.checkouts
        if checkout.machine == machine
    ]
    places = [directory.resolve()]
    if repo is not None:
        places.append(Path(repo.git_directory).parent)
    for place in places:
        holding = [found for found in checkouts if place.is_relative_to(found[0])]
        if holding:
            return max(holding, key=lambda found: len(found[0].parts))[1]
    return None


def standing_then(
    given: Iterable[StandingGiven], member: Member | None, when: datetime
) -> tuple[StandingAnswer, ...]:
    """The standing answers that stood at ``when`` and reach ``member``, in the hub's
    order and form."""
    return tuple(
        StandingAnswer(
            number=row.standing_id,
            reach=row.reach.value,
            given=f"{row.given_at:%Y-%m-%d}",
            text=row.text,
        )
        for row in sorted(given, key=lambda row: row.standing_id)
        if row.given_at <= when
        and (row.withdrawn_at is None or row.withdrawn_at > when)
        and _reaches(row, member)
    )


def _reaches(row: StandingGiven, member: Member | None) -> bool:
    if row.reach is StandingReach.ALL:
        return True
    if member is None:
        return False
    if row.reach is StandingReach.PROGRAM:
        return row.program in member.programs
    return row.member == member.project_id


# --- the user's words -------------------------------------------------------------


def said_records(
    entries: Sequence[UserEntry], record: HandOffRecord, project_id: str | None
) -> tuple[SaidRecordView, ...]:
    """The hub's records of ``entries``, oldest first, as it would have made them. Only
    the numbers are not the real ones."""
    return tuple(
        SaidRecordView(
            id=number,
            source=SaidSource.SESSION,
            session_id=record.session,
            entry_uuid=entry.entry_uuid,
            machine=_REPLAY_MACHINE,
            project_id=project_id,
            directory=record.cwd,
            text=entry.words[:SAID_TEXT_MAX_CHARS],
            text_cut=len(entry.words) > SAID_TEXT_MAX_CHARS,
            question=None
            if entry.question is None
            else entry.question[-SAID_QUESTION_MAX_CHARS:],
            question_cut=entry.question is not None
            and len(entry.question) > SAID_QUESTION_MAX_CHARS,
            written_at=entry.written_at,
            expires_at=entry.written_at,
        )
        for number, entry in enumerate(entries, start=1)
    )
