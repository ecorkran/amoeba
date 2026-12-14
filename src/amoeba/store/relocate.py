"""Copying a store to a new path (slice 228, D2 step 2).

The source is only ever read, through a read-only connection, so a failure anywhere
leaves it as it was. The copy goes with ``Connection.backup``, a consistent snapshot
even with writers. This module takes both paths as arguments and imports nothing from
``config``.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

#: Files SQLite keeps beside a database in WAL mode.
SIDECAR_SUFFIXES: Final = ("-wal", "-shm")


def open_read_only(path: Path) -> sqlite3.Connection:
    """A connection that cannot write ``path`` and never creates it."""
    return sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)


def backup_store(old: Path, new: Path) -> None:
    """Copy the store at ``old`` to ``new`` with SQLite's backup call.

    The source is opened read-only, so this can never create a store; the copy is a
    consistent snapshot even with writers, and holds what is in the write-ahead log.
    The one copy the set-aside of a local store and a hub backup share.
    """
    with (
        closing(open_read_only(old)) as source,
        closing(sqlite3.connect(new)) as target,
    ):
        source.backup(target)
