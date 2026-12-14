"""Members in several programs, seeded through the store (slice 267).

``demo`` holds provider and consumer, the consumer depending on the provider;
``second`` holds other. Tests put members in further programs with ``join``.
"""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from store.seed import insert_membership
from store_open import open_local_store

from amoeba.operations.set_up_models import SetUpOutcome
from amoeba.store.programs import upsert_pair, upsert_program
from amoeba.store.store import Store
from amoeba.store.vocabulary import ConsumedMode
from operations.set_up_support import run_set_up

NOW: Final = datetime(2026, 11, 9, 12, 0, tzinfo=UTC)
PROJECTS: Final = [
    ("provider-id", "provider"),
    ("consumer-id", "consumer"),
    ("other-id", "other"),
]
RULES: Final = {"rules_paths": ["CLAUDE.md"]}


@contextmanager
def two_programs(tmp_path: Path) -> Generator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as store:
        first = run_set_up(
            store,
            {
                "program": "demo",
                "members": [
                    {"project": "provider", **RULES},
                    {
                        "project": "consumer",
                        **RULES,
                        "depends_on": [
                            {"provider": "provider", "consumed": "from_source"}
                        ],
                    },
                ],
            },
            projects=PROJECTS,
        )
        second = run_set_up(
            store,
            {"program": "second", "members": [{"project": "other", **RULES}]},
            projects=PROJECTS,
        )
        assert first.outcome is second.outcome is SetUpOutcome.APPLIED
        yield store


def join(store: Store, member_id: str, program_id: str) -> None:
    with store.write() as transaction:
        insert_membership(
            transaction, member_id=member_id, program_id=program_id, added_at=NOW
        )


def pair(store: Store, program_id: str, provider_id: str, consumer_id: str) -> None:
    with store.write() as transaction:
        upsert_pair(
            transaction,
            program_id=program_id,
            provider_id=provider_id,
            consumer_id=consumer_id,
            consumed=ConsumedMode.FROM_SOURCE,
            now=NOW,
        )


def concept(store: Store, program_id: str, member_id: str | None) -> None:
    with store.write() as transaction:
        upsert_program(
            transaction,
            program_id=program_id,
            concept_member=member_id,
            concept_path=None if member_id is None else "docs/concept.md",
            now=NOW,
        )


def snapshot(store: Store, *, without: tuple[str, ...] = ()) -> dict[str, list[str]]:
    """Every row of every table but those named, to show what a call left alone."""
    with store.read() as transaction:
        tables = [
            str(row[0])
            for row in transaction.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        ]
        return {
            table: sorted(
                repr(tuple(row))
                for row in transaction.execute(f"SELECT * FROM {table}").fetchall()
            )
            for table in tables
            if table not in without
        }
