"""Every row of a store, to compare before and after a call that must write nothing."""

from __future__ import annotations

from amoeba.store.store import Store


def all_rows(
    store: Store, skip: str | None = None
) -> dict[str, list[tuple[object, ...]]]:
    """Each table's rows by its name, less those of ``skip``."""
    with store.read() as transaction:
        tables = [
            str(row[0])
            for row in transaction.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        return {
            table: [tuple(row) for row in transaction.execute(f"SELECT * FROM {table}")]
            for table in tables
            if table != skip
        }
