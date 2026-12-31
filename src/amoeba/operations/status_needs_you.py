"""The part of ``needs_you`` that ``status`` shows for its scope (slice 383, D3).

The entries are ``needs_you_in``'s own, so the two never disagree on what needs the PM.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
from dataclasses import dataclass
from datetime import datetime

from amoeba.config.user_config import UserConfig
from amoeba.operations.needs_you import needs_you_in
from amoeba.operations.needs_you_models import NeedsYouEntry, WaitingWork
from amoeba.operations.status_machine_models import MachineEntry
from amoeba.store.store import Store


@dataclass(frozen=True)
class ScopedNeeds:
    """What needs the PM in a scope, and what waits for each machine to call."""

    entries: tuple[NeedsYouEntry, ...]
    #: How many entries are about members outside the scope.
    elsewhere: int
    #: By machine name; every machine's, whatever the scope.
    waiting_work: Mapping[str, tuple[WaitingWork, ...]]

    def beside(self, machines: tuple[MachineEntry, ...]) -> tuple[MachineEntry, ...]:
        """``machines``, each with its waiting work. One that joined after the entries
        were read has none yet."""
        return tuple(
            machine.model_copy(
                update={"waiting_work": self.waiting_work.get(machine.name, ())}
            )
            for machine in machines
        )


def read_scoped_needs(
    store: Store,
    config: UserConfig,
    now: datetime,
    hub_door_version: int,
    member_ids: Collection[str] | None,
) -> ScopedNeeds:
    """The entries of ``member_ids`` and every entry with no member; every entry when
    ``member_ids`` is ``None``."""
    with store.read() as transaction:
        entries, machines = needs_you_in(transaction, config, now, hub_door_version)
    shown = tuple(
        entry
        for entry in entries
        if member_ids is None or entry.member is None or entry.member.id in member_ids
    )
    return ScopedNeeds(
        entries=shown,
        elsewhere=len(entries) - len(shown),
        waiting_work={machine.name: machine.waiting_work for machine in machines},
    )
