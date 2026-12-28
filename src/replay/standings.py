"""Every entry of the set with its label, and the state the two give it."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass

from replay.files import SetFiles
from replay.kept import read_entry, read_label
from replay.records import Entry, EntryState, Label, LabelReply, LeftOut, standing_of


@dataclass(frozen=True)
class Standing:
    entry: Entry
    label: Label | None

    @property
    def state(self) -> EntryState:
        return standing_of(self.entry, self.label)[0]

    @property
    def left_out(self) -> LeftOut | None:
        return standing_of(self.entry, self.label)[1]

    @property
    def usable(self) -> LabelReply | None:
        """What the label says, when the entry is counted."""
        usable = self.state is EntryState.USABLE and self.label is not None
        return self.label.reply if usable and self.label else None


@dataclass(frozen=True)
class Standings:
    #: By the entries' ids, in their order.
    by_id: Mapping[str, Standing]
    #: The entries whose label is there and cannot be read.
    unreadable_labels: tuple[str, ...]

    def usable(self) -> dict[str, LabelReply]:
        """The label of each entry that is counted."""
        found = ((key, standing.usable) for key, standing in self.by_id.items())
        return {key: reply for key, reply in found if reply is not None}

    def ids_in(self, state: EntryState) -> list[str]:
        return [key for key, found in self.by_id.items() if found.state is state]

    def lines(self) -> Iterator[str]:
        """How many entries are in each state, and left out for each reason."""
        states = Counter(standing.state for standing in self.by_id.values())
        for state in EntryState:
            yield f"{state}: {states[state]}"
        reasons = Counter(
            standing.left_out
            for standing in self.by_id.values()
            if standing.left_out is not None
        )
        for reason, count in sorted(reasons.items()):
            yield f"  {reason}: {count}"
        yield from self.unreadable_lines()

    def unreadable_lines(self) -> Iterator[str]:
        for entry_id in self.unreadable_labels:
            yield f"to be labelled again, its label cannot be read: {entry_id}"


def read_standings(
    files: SetFiles, entries: Iterable[Entry] | None = None
) -> Standings:
    """The set now. ``entries`` spares reading them when the caller has them all.

    Raises:
        ReplayError: An entry cannot be read.
    """
    if entries is None:
        entries = (read_entry(files, entry_id) for entry_id in files.entry_ids())
    unreadable: list[str] = []
    found = {
        entry.id: Standing(entry, read_label(files, entry.id, unreadable.append))
        for entry in entries
    }
    return Standings(dict(sorted(found.items())), tuple(unreadable))
