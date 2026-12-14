"""A schema-16 store, the last one whose member row holds a program (slice 267).

Modeled on ``schema_15``: migrated to 16 with the migration list cut there, then rows
inserted by plain SQL, so the fixture depends on no store function migration 017
changes. It holds two programs (one with a concept), three active members, two
removed ones (one with no name, as a store from before 012 can hold), a pair of each
consumed mode, and a row in every table that refers to `members`.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Final

import pytest

from amoeba.store import migrations
from amoeba.store.migrations import migrate, migration_files

SCHEMA_SIXTEEN: Final = 16
OWNER: Final = "(SELECT owner_id FROM owners)"
MACHINE: Final = "(SELECT machine_id FROM machines)"
MACHINE_NAME: Final = "desktop"
STAMP: Final = "2026-12-01T00:00:00Z"
REMOVED_AT: Final = "2026-12-02T00:00:00Z"

PROGRAM_WITH_CONCEPT: Final = "trading"
OTHER_PROGRAM: Final = "tools"
CONCEPT_PATH: Final = "docs/concept.md"

DATA: Final = "trading-data"
UI: Final = "trading-ui"
LINTER: Final = "linter"
GONE: Final = "gone"
UNNAMED: Final = "unnamed"

#: Each member's ``members.program_id`` before the migration.
MEMBER_PROGRAMS: Final = {
    DATA: PROGRAM_WITH_CONCEPT,
    UI: PROGRAM_WITH_CONCEPT,
    LINTER: OTHER_PROGRAM,
    GONE: PROGRAM_WITH_CONCEPT,
    UNNAMED: OTHER_PROGRAM,
}
ACTIVE_MEMBERS: Final = (DATA, UI, LINTER)
#: ``registered_at`` differs per member, so a test can tell the rows apart.
REGISTERED_AT: Final = {
    member: f"2026-11-0{day}T00:00:00Z"
    for day, member in enumerate(MEMBER_PROGRAMS, start=1)
}
#: ``(program_id, provider_id, consumer_id, consumed)``.
PAIRS: Final = (
    (PROGRAM_WITH_CONCEPT, DATA, UI, "from_source"),
    (PROGRAM_WITH_CONCEPT, UI, DATA, "from_release"),
)

NAME_TRIGGER: Final = "members_name_required"


def migrate_to_sixteen(connection: sqlite3.Connection) -> None:
    """Bring an empty connection to schema 16 whatever the latest version is."""
    with pytest.MonkeyPatch.context() as patch:
        first = migration_files()[:SCHEMA_SIXTEEN]
        patch.setattr(migrations, "migration_files", lambda: first)
        patch.setattr(migrations, "EXPECTED_SCHEMA_VERSION", SCHEMA_SIXTEEN)
        assert migrate(connection) == SCHEMA_SIXTEEN


def build_schema_16_store(path: Path) -> None:
    """Write a schema-16 store at ``path`` holding the rows described above."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, isolation_level=None)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        migrate_to_sixteen(connection)
        connection.execute("BEGIN")
        _registry(connection)
        _work(connection)
        connection.execute("COMMIT")


def _registry(connection: sqlite3.Connection) -> None:
    connection.execute(
        f"INSERT INTO machines (name, owner_id, created_at) VALUES (?, {OWNER}, ?)",
        (MACHINE_NAME, STAMP),
    )
    for program, member, concept in (
        (PROGRAM_WITH_CONCEPT, DATA, CONCEPT_PATH),
        (OTHER_PROGRAM, None, None),
    ):
        connection.execute(
            "INSERT INTO programs (program_id, concept_member, concept_path, "
            "registered_at, updated_at, owner_id) "
            f"VALUES (?, ?, ?, ?, ?, {OWNER})",
            (program, member, concept, STAMP, STAMP),
        )
    for member in ACTIVE_MEMBERS:
        _member(connection, member, name=member, removed_at=None)
    _member(connection, GONE, name=GONE, removed_at=REMOVED_AT)
    _unnamed_member(connection)
    for program, provider, consumer, consumed in PAIRS:
        connection.execute(
            "INSERT INTO dependency_pairs (program_id, provider_id, consumer_id, "
            "consumed, registered_at, updated_at, owner_id) "
            f"VALUES (?, ?, ?, ?, ?, ?, {OWNER})",
            (program, provider, consumer, consumed, STAMP, STAMP),
        )
    for member in ACTIVE_MEMBERS:
        connection.execute(
            "INSERT INTO checkouts (member_id, machine_id, cf_project_id, path, "
            "owner_id, added_at, updated_at) "
            f"VALUES (?, {MACHINE}, ?, ?, {OWNER}, ?, ?)",
            (member, member, f"/work/{member}", STAMP, STAMP),
        )


def _member(
    connection: sqlite3.Connection,
    member: str,
    *,
    name: str | None,
    removed_at: str | None,
) -> None:
    connection.execute(
        "INSERT INTO members (project_id, program_id, rules_paths, authorize_allow, "
        "authorize_deny, registered_at, updated_at, removed_at, name, origin, "
        "owner_id) VALUES (?, ?, '[\"CLAUDE.md\"]', '[]', '[]', ?, ?, ?, ?, ?, "
        f"{OWNER})",
        (
            member,
            MEMBER_PROGRAMS[member],
            REGISTERED_AT[member],
            STAMP,
            removed_at,
            name,
            f"github.com/acme/{member}",
        ),
    )


def _unnamed_member(connection: sqlite3.Connection) -> None:
    """A removed member from before 012: the name trigger is lifted for its insert."""
    row = connection.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'trigger' AND name = ?",
        (NAME_TRIGGER,),
    ).fetchone()
    connection.execute(f"DROP TRIGGER {NAME_TRIGGER}")
    _member(connection, UNNAMED, name=None, removed_at=REMOVED_AT)
    connection.execute(row[0])


def _work(connection: sqlite3.Connection) -> None:
    """One row in each table that refers to a member, and the answer to a question."""
    connection.execute(
        "INSERT INTO releases (member_id, commit_sha, version, changed, touched, "
        "reported_at, owner_id) "
        f"VALUES (?, 'abc123', '1.0.0', 'a change', '[]', ?, {OWNER})",
        (DATA, STAMP),
    )
    connection.execute(
        "INSERT INTO questions (run_id, paused_at, member_id, question, checkout, "
        "state, claimed_at, updated_at, owner_id, machine_id) "
        "VALUES ('run-1', ?, ?, 'What limit?', '/work/trading-ui', 'answered', ?, ?, "
        f"{OWNER}, {MACHINE})",
        (STAMP, UI, STAMP, STAMP),
    )
    connection.execute(
        "INSERT INTO answers (run_id, paused_at, answered_by, answer, recorded_at, "
        f"owner_id) VALUES ('run-1', ?, 'pm', 'Three hundred.', ?, {OWNER})",
        (STAMP, STAMP),
    )
    connection.execute(
        "INSERT INTO messages (message_id, kind, from_member, to_member, depth, "
        "subject, body, state, created_at, state_changed_at, expires_at, owner_id) "
        "VALUES ('request-1', 'request', ?, ?, 1, 'A column', 'Please.', 'open', ?, "
        f"?, '2030-01-01T00:00:00Z', {OWNER})",
        (UI, DATA, STAMP, STAMP),
    )
    connection.execute(
        "INSERT INTO deliveries (member_id, message_id, event, created_at, owner_id) "
        f"VALUES (?, 'request-1', 'sent', ?, {OWNER})",
        (DATA, STAMP),
    )
    connection.execute(
        "INSERT INTO message_rejections (member_id, operation, code, detail, "
        "created_at, owner_id) "
        f"VALUES (?, 'send', 'malformed', 'no one', ?, {OWNER})",
        (UI, STAMP),
    )
    connection.execute(
        "INSERT INTO sessions (session_id, member_id, client, directory, started_at, "
        "heartbeat_at, client_version, door_version, owner_id, machine_id) "
        "VALUES ('session-1', ?, 'claude-code', '/work/trading-ui', ?, ?, '0.3.8', 5, "
        f"{OWNER}, {MACHINE})",
        (UI, STAMP, STAMP),
    )
    connection.execute(
        "INSERT INTO wakes (wake_id, member_id, command, started_at, deadline_at, "
        "owner_id, machine_id) "
        f"VALUES ('wake-1', ?, 'true', ?, ?, {OWNER}, {MACHINE})",
        (DATA, STAMP, STAMP),
    )
    connection.execute(
        "INSERT INTO standing_answers (text, reach, member_id, given_at, owner_id) "
        f"VALUES ('Keep it small.', 'member', ?, ?, {OWNER})",
        (LINTER, STAMP),
    )
