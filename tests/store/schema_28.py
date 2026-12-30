"""A schema-28 store, the last one whose cases hold no orders (slice 323).

``schema_27``'s store migrated on to 28, with one case more that fills every column,
look-ups among them, and then a last one that was deleted: the next case's number is
above every row there is. The rows are plain SQL, so the fixture depends on no store
function a later migration changes.
"""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.case_values import CaseState
from amoeba.store.migrations import migrate, migration_files
from store.case_support import OPENED, case_row, insert_case_row
from store.schema_27 import build_schema_27_store

SCHEMA_TWENTY_EIGHT: Final = 28
#: The number of the case that fills every column.
FULL_CASE: Final = len(CaseState) + 1
#: The number of the case that was deleted: the highest one given.
DELETED_CASE: Final = FULL_CASE + 1
_LOOK_UP: Final[dict[str, object]] = {
    "number": 1,
    "name": "git_tags",
    "arguments": {"name": "0.9.0"},
    "known": True,
    "fact": "v0.9.0, tagged 2026-11-19",
    "answer": "v0.9.0 2026-11-19",
    "cut": False,
    "seconds": 0.2,
}
#: As schema 28 stored it: with no ``path``.
_BASIS: Final[dict[str, object]] = {
    "kind": "look_up",
    "number": 1,
    "given_at": OPENED,
    "text": "v0.9.0, tagged 2026-11-19",
    "question": None,
}


def migrate_to_twenty_eight(connection: sqlite3.Connection) -> None:
    """Bring a connection to schema 28 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_TWENTY_EIGHT]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_TWENTY_EIGHT)
        assert migrate(connection) == SCHEMA_TWENTY_EIGHT


def full_case() -> dict[str, object]:
    """A case that was settled, declined and closed by the user's words: nothing in it
    is null."""
    return case_row(
        CaseState.CLOSED,
        message_cut=1,
        requests=json.dumps([{"entry_uuid": "entry-1", "text": "Go.", "cut": False}]),
        seen_entries=json.dumps(["entry-1"]),
        reason="declined",
        detail="I left it.",
        judged_at=OPENED,
        decision="It is released.",
        based_on=json.dumps([_BASIS]),
        decision_no=2,
        cost_usd=0.16,
        seconds=31.5,
        closed_reason="he_wrote",
        closed_said=1,
        closed_words="Go on.",
        look_ups=json.dumps([_LOOK_UP]),
    )


def build_schema_28_store(path: Path) -> None:
    """Write a schema-28 store at ``path`` holding the rows described above."""
    build_schema_27_store(path)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_twenty_eight(connection)
        connection.execute("BEGIN")
        assert insert_case_row(connection, full_case()) == FULL_CASE
        last = insert_case_row(connection, case_row(CaseState.FOR_PM))
        assert last == DELETED_CASE
        connection.execute("DELETE FROM cases WHERE case_id = ?", (last,))
        connection.execute("COMMIT")
