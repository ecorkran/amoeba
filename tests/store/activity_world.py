"""Two programs, five members and three machines for the activity tests (slice 384)."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from typing import Final

from amoeba.store import sql_machines
from amoeba.store.callers import ActingMachine
from amoeba.store.machine_removal import close_machine_work
from amoeba.store.machines import (
    LOCAL_MACHINE_NAME,
    machine_id_by_name,
    remove_machine,
)
from amoeba.store.programs import remove_member
from amoeba.store.row_values import encode_timestamp
from amoeba.store.store import Store, Transaction
from store.seed import insert_checkout, insert_member, insert_membership, insert_program

START: Final = datetime(2026, 12, 20, 10, 0, tzinfo=UTC)
#: When the list is read: after every row, before any word expires.
READ_AT: Final = START + timedelta(days=10)
SAID_EXPIRES: Final = START + timedelta(days=30)

ALPHA: Final = "alpha"
BETA: Final = "beta"
BOTH: Final = "m-both"
ONE: Final = "m-one"
TWO: Final = "m-two"
#: Removed; ``HEIR`` has its old name now.
GONE: Final = "m-gone"
HEIR: Final = "m-heir"
REUSED_NAME: Final = "keeper"

#: Every member's programs, written by hand; a removed member keeps its own.
PROGRAMS_OF: Final[dict[str, frozenset[str]]] = {
    BOTH: frozenset({ALPHA, BETA}),
    ONE: frozenset({ALPHA}),
    TWO: frozenset({BETA}),
    GONE: frozenset({ALPHA}),
    HEIR: frozenset({BETA}),
}
NAMES: Final = {
    BOTH: "both",
    ONE: "one",
    TWO: "two",
    GONE: REUSED_NAME,
    HEIR: REUSED_NAME,
}

LOCAL: Final = LOCAL_MACHINE_NAME
DESKTOP: Final = "desktop"
#: Removed by ``remove_old_machine``; its checkouts went with it.
OLD: Final = "old"
#: The project id that is ``ONE``'s on ``LOCAL`` and ``TWO``'s on ``DESKTOP``.
SHARED_PROJECT: Final = "cf-shared"
#: Whose project ``SHARED_PROJECT`` is on each machine.
MEMBER_AT: Final = {LOCAL: ONE, DESKTOP: TWO}


def at(minutes: float) -> datetime:
    """``minutes`` after the world's start."""
    return START + timedelta(minutes=minutes)


def build_world(store: Store) -> None:
    """The programs, members, machines and checkouts above, with ``OLD`` still there."""
    with store.write() as transaction:
        for program in (ALPHA, BETA):
            insert_program(
                transaction,
                program_id=program,
                concept_member=None,
                concept_path=None,
                registered_at=START,
                updated_at=START,
            )
        for member, programs in PROGRAMS_OF.items():
            first, *others = sorted(programs)
            insert_member(
                transaction,
                project_id=member,
                program_id=first,
                rules_paths=(),
                authorize_allow=(),
                authorize_deny=(),
                registered_at=START,
                updated_at=START,
                name=NAMES[member],
            )
            for program in others:
                insert_membership(
                    transaction, member_id=member, program_id=program, added_at=START
                )
            if member == GONE:
                assert remove_member(transaction, GONE, START)
        owner_id = transaction.acting("machines").owner_id
        for machine in (DESKTOP, OLD):
            transaction.execute(
                sql_machines.INSERT_MACHINE_NO_TOKEN,
                (machine, owner_id, encode_timestamp(START)),
            )
    for machine, member in MEMBER_AT.items():
        with write_on(store, machine) as transaction:
            insert_checkout(
                transaction,
                member_id=member,
                cf_project_id=SHARED_PROJECT,
                path=f"/work/{member}",
                now=START,
            )


@contextmanager
def write_on(store: Store, machine: str) -> Generator[Transaction]:
    """A write transaction that acts as ``machine``; the store acts as ``LOCAL``
    again after it."""
    with store.read() as transaction:
        ids = {name: machine_id_by_name(transaction, name) for name in (machine, LOCAL)}
        owner_id = transaction.acting("machines").owner_id
    wanted, local = ids[machine], ids[LOCAL]
    assert wanted is not None and local is not None
    store.act_as(ActingMachine(wanted, owner_id))
    try:
        with store.write() as transaction:
            yield transaction
    finally:
        store.act_as(ActingMachine(local, owner_id))


def remove_old_machine(store: Store, now: datetime) -> None:
    """Remove ``OLD`` as ``hub rm`` does."""
    with store.write() as transaction:
        machine_id = machine_id_by_name(transaction, OLD)
        assert machine_id is not None
        close_machine_work(transaction, machine_id, OLD, now)
        assert remove_machine(transaction, OLD, now)
