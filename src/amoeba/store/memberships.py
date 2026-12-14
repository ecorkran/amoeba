"""Which programs a member is in (slice 267, D1, D3).

A membership is one row per member and program. Whether it is active is the member's
``removed_at``: a removed member keeps its rows, which say what it was in. Every
function takes an open transaction (``Store.read()`` or ``Store.write()``).
"""

from __future__ import annotations

from datetime import datetime

from amoeba.store import sql, sql_memberships
from amoeba.store.errors import StoreRowError
from amoeba.store.models import Member
from amoeba.store.programs import member_from_row
from amoeba.store.row_values import encode_timestamp, text
from amoeba.store.store import Transaction


def programs_of(transaction: Transaction, member_id: str) -> tuple[str, ...]:
    """The program ids of the member's rows, sorted; a removed member's too."""
    rows = transaction.execute(sql_memberships.SELECT_PROGRAMS_OF, (member_id,))
    return tuple(text(row[0], "memberships.program_id") for row in rows)


def is_in_program(transaction: Transaction, member_id: str, program_id: str) -> bool:
    row = transaction.execute(
        sql_memberships.SELECT_IS_IN_PROGRAM, (member_id, program_id)
    ).fetchone()
    return row is not None


def add_membership(
    transaction: Transaction, member_id: str, program_id: str, now: datetime
) -> bool:
    """Put the member in the program; ``False`` when it was there."""
    if is_in_program(transaction, member_id, program_id):
        return False
    transaction.execute(
        sql_memberships.INSERT_MEMBERSHIP,
        (
            member_id,
            program_id,
            encode_timestamp(now),
            transaction.acting("memberships").owner_id,
        ),
    )
    return True


def leave_program(transaction: Transaction, member_id: str, program_id: str) -> bool:
    """Delete the member's pairs in the program, then its row; ``False`` when it had
    none. Only for a member that stays in another program: leaving the last one is
    removing the member."""
    transaction.execute(
        sql.DELETE_PAIRS_OF_MEMBER_IN_PROGRAM, (program_id, member_id, member_id)
    )
    cursor = transaction.execute(
        sql_memberships.DELETE_MEMBERSHIP, (member_id, program_id)
    )
    return cursor.rowcount == 1


def keep_only_program(
    transaction: Transaction, member_id: str, program_id: str
) -> None:
    """Delete the member's other rows: it came back naming this program (D4, rule 5).
    A removed member has no pairs, so no pair names a deleted row."""
    transaction.execute(
        sql_memberships.DELETE_OTHER_MEMBERSHIPS, (member_id, program_id)
    )


def programs_of_pair(
    transaction: Transaction, provider_id: str, consumer_id: str
) -> tuple[str, ...]:
    """The programs that hold this pair, sorted."""
    rows = transaction.execute(sql.SELECT_PROGRAMS_OF_PAIR, (provider_id, consumer_id))
    return tuple(text(row[0], "dependency_pairs.program_id") for row in rows)


def active_members(transaction: Transaction) -> tuple[Member, ...]:
    """Every active member once, however many programs it is in, by id."""
    rows = transaction.execute(sql.SELECT_ACTIVE_MEMBERS).fetchall()
    return tuple(member_from_row(row) for row in rows)


def sole_program(programs: tuple[str, ...]) -> str:
    """The one program in ``programs``. Temporary: it holds callers to today's
    behavior while nothing can put a member in two programs, and task 6.2 of slice
    267 deletes it.

    Raises:
        StoreRowError: ``programs`` is empty or has several.
    """
    if len(programs) != 1:
        raise StoreRowError(f"expected a member of one program, found {programs!r}")
    return programs[0]
