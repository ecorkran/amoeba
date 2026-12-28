"""Building the replay set from the day logs, the cases and the transcripts (slice 321,
Data Flow 1 and D10)."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path

from replay.files import SetFiles
from replay.git_calls import GitFailed
from replay.installed import Installed, read_installed
from replay.kept import read_entry, write_entry
from replay.known_then import known_then
from replay.past_repo import repo_then
from replay.records import Entry, EntryState, HandOffRecord, LeftOut, Source
from replay.settings import ENTRY_AGE_DAYS
from replay.sources import (
    DayLog,
    Transcript,
    entry_id_of,
    find_hand_off,
    old_logs_directory,
    read_day_logs,
    read_transcripts,
)

#: A case's own number, among its fields.
_CASE_NUMBER = "case"


@dataclass
class Built:
    """What one ``build`` did, and the set after it."""

    has_cases: bool
    added: int = 0
    #: Hand-offs for which git failed: the next ``build`` tries them again.
    not_added: int = 0
    aged: int = 0
    #: How many entries are in each state, and left out for each reason.
    states: Counter[EntryState] = field(default_factory=Counter[EntryState])
    reasons: Counter[LeftOut] = field(default_factory=Counter[LeftOut])
    #: The day files with lines that cannot be read, and how many.
    unreadable: dict[Path, int] = field(default_factory=dict[Path, int])
    removed: list[Path] = field(default_factory=list[Path])

    def lines(self) -> Iterator[str]:
        """What to print: counts, reasons and file names."""
        if not self.has_cases:
            yield "the installed amoeba has no cases yet; only its day logs are used"
        yield f"added: {self.added}"
        for state in (EntryState.WAITING, EntryState.TO_LABEL, EntryState.LEFT_OUT):
            yield f"{state}: {self.states[state]}"
        for reason, count in sorted(self.reasons.items()):
            yield f"  {reason}: {count}"
        if self.not_added:
            yield f"not added, because git failed: {self.not_added}; run build again"
        if self.aged:
            yield f"deleted, older than {ENTRY_AGE_DAYS} days: {self.aged}"
        for path, count in self.unreadable.items():
            yield f"kept, with lines that cannot be read: {path} ({count})"
        for path in self.removed:
            yield f"removed, its hand-offs are in the set: {path.name}"


def build(files: SetFiles, now: datetime) -> Built:
    """Bring the set up to date.

    Raises:
        ReplayError: The installed Amoeba failed, or an entry cannot be read.
    """
    entries = {entry_id: read_entry(files, entry_id) for entry_id in files.entry_ids()}
    installed = read_installed(_case_numbers(entries.values()))
    logs = read_day_logs()
    oldest = now - timedelta(days=ENTRY_AGE_DAYS)
    built = Built(has_cases=installed.cases is not None)

    recorded = [record for log in logs for record in log.records]
    fresh = {
        entry_id_of(record): record
        for record in (*recorded, *(installed.cases or ()))
        if record.at >= oldest
    }
    new = {key: record for key, record in fresh.items() if key not in entries}
    waiting = [entry for entry in entries.values() if entry.state is EntryState.WAITING]
    for entry in _made(new, waiting, installed, built):
        built.added += entry.id not in entries
        write_entry(files, entry)
        entries[entry.id] = entry

    for entry in [entry for entry in entries.values() if entry.record.at < oldest]:
        files.label(entry.id).unlink(missing_ok=True)
        files.entry(entry.id).unlink()
        del entries[entry.id]
        built.aged += 1
    _remove_used(logs, set(entries), oldest, now, built)
    for entry in entries.values():
        built.states[entry.state] += 1
        if entry.left_out is not None:
            built.reasons[entry.left_out] += 1
    return built


def _case_numbers(entries: Iterable[Entry]) -> set[int]:
    numbers = (
        entry.record.fields[_CASE_NUMBER]
        for entry in entries
        if entry.record.source is Source.CASE
    )
    return {number for number in numbers if isinstance(number, int)}


def _made(
    new: dict[str, HandOffRecord],
    waiting: Iterable[Entry],
    installed: Installed,
    built: Built,
) -> Iterator[Entry]:
    """Each new entry, and each waiting one that changed. One transcript is read at a
    time, once for all that need it."""
    new_of: defaultdict[str, list[str]] = defaultdict(list)
    waiting_of: defaultdict[str, list[Entry]] = defaultdict(list)
    for entry_id, record in new.items():
        new_of[record.session].append(entry_id)
    for entry in waiting:
        waiting_of[entry.record.session].append(entry)
    for session in dict.fromkeys((*new_of, *waiting_of)):
        transcripts = read_transcripts(session)
        for entry_id in new_of[session]:
            try:
                yield _new_entry(entry_id, new[entry_id], transcripts, installed)
            except GitFailed:
                built.not_added += 1  # said, and the next `build` tries again
        for entry in waiting_of[session]:
            looked_again = _looked_again(entry, transcripts)
            if looked_again != entry:
                yield looked_again


def _new_entry(
    entry_id: str,
    record: HandOffRecord,
    transcripts: list[Transcript],
    installed: Installed,
) -> Entry:
    """Raises ``GitFailed`` when git failed or took too long."""

    def left_out(reason: LeftOut) -> Entry:
        state = EntryState.LEFT_OUT
        return Entry(id=entry_id, record=record, state=state, left_out=reason)

    found = find_hand_off(record, transcripts)
    if isinstance(found, LeftOut):
        return left_out(found)
    repo = repo_then(Path(record.cwd), record.at)
    if isinstance(repo, LeftOut):
        return left_out(repo)
    known = known_then(record, found, repo, installed)
    return Entry(
        id=entry_id,
        record=record,
        state=EntryState.TO_LABEL if found.replies else EntryState.WAITING,
        known=known.judge,
        said=known.said,
        replies=found.replies,
        repo=repo,
        main_rules=known.main_rules,
        files_unknown=known.files_unknown,
    )


def _looked_again(entry: Entry, transcripts: list[Transcript]) -> Entry:
    """A waiting entry with the replies there are by now; left out when its hand-off
    can no longer be found."""
    found = find_hand_off(entry.record, transcripts)
    if isinstance(found, LeftOut):
        changed = {"state": EntryState.LEFT_OUT, "left_out": found}
    elif found.replies:
        changed = {"state": EntryState.TO_LABEL, "replies": found.replies}
    else:
        return entry
    return entry.model_copy(update=changed)


def _remove_used(
    logs: Iterable[DayLog],
    entry_ids: set[str],
    oldest: datetime,
    now: datetime,
    built: Built,
) -> None:
    """Delete each day file whose day is over and whose every line is in the set, or is
    too old for it."""
    for log in logs:
        if log.unreadable:
            built.unreadable[log.path] = log.unreadable
            continue
        in_set = all(
            record.at < oldest or entry_id_of(record) in entry_ids
            for record in log.records
        )
        if in_set and log.day < now.astimezone(UTC).date():
            log.path.unlink()
            built.removed.append(log.path)
    directory = old_logs_directory()
    if directory.is_dir() and not any(directory.iterdir()):
        directory.rmdir()
