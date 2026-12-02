"""A client home with a local store, and join codes, for the join tests (slice 270)."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path

from store_open import open_local_store

from amoeba.client.client_file import load_client_file
from amoeba.config.home import StateLayout, state_layout
from amoeba.store.machine_invites import read_invite, set_invite
from amoeba.wire.join_code import derive_key, new_code
from hub.in_process_hub import InProcessHub

NOW = datetime(2026, 11, 21, 12, 0, tzinfo=UTC)


def code_for(hub: InProcessHub, machine: str, minutes: float = 10) -> str:
    """Set a waiting code for ``machine`` as ``hub invite`` would (a new machine, or an
    existing one whose token ends) and return it, the eight characters."""
    code = new_code()
    key = derive_key(code, machine, hub.cert_path.read_text(encoding="utf-8"))
    now = hub.rig.clock()
    with hub.rig.open_store() as store, store.write() as transaction:
        set_invite(transaction, machine, key, now + timedelta(minutes=minutes), now)
    return code


def joined_token() -> str:
    """The token a join wrote to this home's client file (an invite makes none)."""
    layout = client_layout()
    return load_client_file(layout.client_file, layout.pinned_cert).token


def code_reader(hub: InProcessHub, machine: str) -> Callable[[], str]:
    """A ``read_code`` for ``join`` and ``adopt``: sets the waiting code when asked."""
    return lambda: code_for(hub, machine)


def join_words(hub: InProcessHub, machine: str = "alpha") -> list[str]:
    """The words after ``join`` or ``adopt`` on a command line: the hub's address,
    ``--id`` and a waiting code, set now."""
    return [hub.address, "--id", machine, "--code", code_for(hub, machine)]


def wrong_tries_of(hub: InProcessHub, machine: str) -> int:
    """The wrong tries counted against the machine's waiting code."""
    with hub.rig.open_store() as store, store.read() as transaction:
        invite = read_invite(transaction, machine)
    assert invite is not None
    return invite.wrong_tries


def client_layout() -> StateLayout:
    return state_layout()


def make_local_store(layout: StateLayout, *programs: str) -> Path:
    """A migrated local store holding these program ids."""
    with open_local_store(layout.store_path) as store, store.write() as transaction:
        for program in programs:
            transaction.execute(
                "INSERT INTO programs (program_id, registered_at, updated_at, "
                "owner_id) VALUES (?, ?, ?, ?)",
                (
                    program,
                    NOW.isoformat(),
                    NOW.isoformat(),
                    transaction.acting("programs").owner_id,
                ),
            )
    return layout.store_path


def program_ids(store_path: Path) -> list[str]:
    with closing(sqlite3.connect(store_path)) as connection:
        return sorted(
            r[0] for r in connection.execute("SELECT program_id FROM programs")
        )


def files_of(root: Path) -> list[str]:
    return sorted(str(p.relative_to(root)) for p in root.rglob("*"))
