"""Membership as its own record, with a member in two programs (slice 267, D3)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from store_open import open_local_store

from amoeba.store.decisions import answers_since
from amoeba.store.errors import StoreIntegrityError, StoreRowError
from amoeba.store.memberships import (
    active_members,
    add_membership,
    is_in_program,
    keep_only_program,
    leave_program,
    programs_of,
    programs_of_pair,
    sole_program,
)
from amoeba.store.programs import (
    get_pair,
    members_of,
    pairs_of,
    remove_member,
    remove_pair,
    upsert_pair,
)
from amoeba.store.settled import settled_since
from amoeba.store.standing import give_standing, standing_reaching
from amoeba.store.store import Store, Transaction
from amoeba.store.vocabulary import ConsumedMode, StandingReach
from store.decision_support import FIRST, waiting_then_pm
from store.question_support import NOW
from store.seed import insert_member, insert_membership, insert_program

LATER = NOW + timedelta(days=1)
P = "program-p"
Q = "program-q"
R = "program-r"
#: In P and Q.
SHARED = "shared"
#: In P and Q too, so the two can hold one pair in each.
PEER = "peer"
#: In P only.
SOLO = "solo"
PAIRS_QUERY = "SELECT program_id, provider_id FROM dependency_pairs ORDER BY 1, 2"


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with open_local_store(tmp_path / "amoeba.sqlite3") as opened:
        with opened.write() as transaction:
            _seed(transaction)
        yield opened


def _seed(transaction: Transaction) -> None:
    for program in (P, Q, R):
        insert_program(
            transaction,
            program_id=program,
            concept_member=None,
            concept_path=None,
            registered_at=NOW,
            updated_at=NOW,
        )
    for member in (SHARED, PEER, SOLO):
        insert_member(
            transaction,
            project_id=member,
            program_id=P,
            rules_paths=(),
            authorize_allow=(),
            authorize_deny=(),
            registered_at=NOW,
            updated_at=NOW,
        )
    for member in (SHARED, PEER):
        insert_membership(transaction, member_id=member, program_id=Q, added_at=NOW)


def _pair(transaction: Transaction, program: str, provider: str = PEER) -> bool:
    return upsert_pair(
        transaction,
        program_id=program,
        provider_id=provider,
        consumer_id=SHARED,
        consumed=ConsumedMode.FROM_SOURCE,
        now=NOW,
    )


def _rows(transaction: Transaction, statement: str) -> list[tuple[object, ...]]:
    return [tuple(row) for row in transaction.execute(statement)]


def test_programs_of_is_sorted_and_is_in_program_reads_the_row(store: Store) -> None:
    with store.read() as transaction:
        assert programs_of(transaction, SHARED) == (P, Q)
        assert programs_of(transaction, SOLO) == (P,)
        assert programs_of(transaction, "nobody") == ()
        assert is_in_program(transaction, SHARED, Q)
        assert not is_in_program(transaction, SOLO, Q)


def test_a_removed_member_keeps_its_rows_and_its_pairs_go(store: Store) -> None:
    with store.write() as transaction:
        _pair(transaction, P)
        _pair(transaction, Q)
        assert remove_member(transaction, SHARED, LATER)

    with store.read() as transaction:
        assert programs_of(transaction, SHARED) == (P, Q)
        assert is_in_program(transaction, SHARED, Q)
        assert _rows(transaction, PAIRS_QUERY) == []
        assert [m.project_id for m in members_of(transaction, Q)] == [PEER]


def test_adding_a_membership_twice_writes_one_row(store: Store) -> None:
    with store.write() as transaction:
        assert add_membership(transaction, SOLO, Q, NOW)
        assert not add_membership(transaction, SOLO, Q, LATER)
        assert programs_of(transaction, SOLO) == (P, Q)


def test_leaving_a_program_deletes_the_pairs_in_it_only(store: Store) -> None:
    with store.write() as transaction:
        _pair(transaction, P)
        _pair(transaction, Q)
        assert leave_program(transaction, SHARED, P)
        assert not leave_program(transaction, SHARED, P)

    with store.read() as transaction:
        assert programs_of(transaction, SHARED) == (Q,)
        assert _rows(transaction, PAIRS_QUERY) == [(Q, PEER)]
        assert programs_of(transaction, PEER) == (P, Q)


def test_keep_only_program_leaves_one_row(store: Store) -> None:
    with store.write() as transaction:
        keep_only_program(transaction, SHARED, Q)

    with store.read() as transaction:
        assert programs_of(transaction, SHARED) == (Q,)
        assert programs_of(transaction, PEER) == (P, Q)


def test_active_members_gives_each_once_and_no_removed_one(store: Store) -> None:
    with store.write() as transaction:
        remove_member(transaction, SOLO, LATER)

    with store.read() as transaction:
        assert [m.project_id for m in active_members(transaction)] == [PEER, SHARED]


def test_one_pair_in_two_programs_is_two_rows_each_named(store: Store) -> None:
    with store.write() as transaction:
        assert _pair(transaction, P)
        assert _pair(transaction, Q)
        assert not _pair(transaction, Q)

    with store.write() as transaction:
        assert programs_of_pair(transaction, PEER, SHARED) == (P, Q)
        assert upsert_pair(
            transaction,
            program_id=P,
            provider_id=PEER,
            consumer_id=SHARED,
            consumed=ConsumedMode.FROM_RELEASE,
            now=LATER,
        )
        in_p = get_pair(transaction, P, PEER, SHARED)
        in_q = get_pair(transaction, Q, PEER, SHARED)
        assert in_p is not None and in_q is not None
        assert in_p.consumed is ConsumedMode.FROM_RELEASE
        assert in_q.consumed is ConsumedMode.FROM_SOURCE
        assert remove_pair(transaction, P, PEER, SHARED)
        assert programs_of_pair(transaction, PEER, SHARED) == (Q,)
        assert pairs_of(transaction, P) == ()


def test_a_pair_in_a_program_one_end_is_not_in_is_refused(store: Store) -> None:
    with pytest.raises(StoreIntegrityError), store.write() as transaction:
        _pair(transaction, Q, provider=SOLO)


def test_a_membership_a_pair_names_cannot_be_deleted(store: Store) -> None:
    with store.write() as transaction:
        _pair(transaction, P)

    with pytest.raises(StoreIntegrityError), store.write() as transaction:
        transaction.execute(
            "DELETE FROM memberships WHERE member_id = ? AND program_id = ?",
            (SHARED, P),
        )


def test_program_standing_answers_reach_every_program_of_the_member(
    store: Store,
) -> None:
    with store.write() as transaction:
        for text, reach, program, member in (
            ("for P", StandingReach.PROGRAM, P, None),
            ("for Q", StandingReach.PROGRAM, Q, None),
            ("for R", StandingReach.PROGRAM, R, None),
            ("for all", StandingReach.ALL, None, None),
            ("for shared", StandingReach.MEMBER, None, SHARED),
        ):
            give_standing(transaction, text, reach, program, member, NOW)

    with store.read() as transaction:
        reaching = standing_reaching(transaction, SHARED)
        solo = standing_reaching(transaction, SOLO)

    assert [row.text for row in reaching] == ["for P", "for Q", "for all", "for shared"]
    assert [row.text for row in solo] == ["for P", "for all"]


@pytest.mark.parametrize("removed", [False, True])
def test_decisions_and_settled_questions_carry_every_program(
    store: Store, removed: bool
) -> None:
    waiting_then_pm(store, FIRST, SHARED, 1)
    with store.write() as transaction:
        transaction.execute(
            "UPDATE answers SET resume_outcome = 'resumed' WHERE run_id = ?",
            (FIRST.run_id,),
        )
        if removed:
            remove_member(transaction, SHARED, LATER)

    with store.read() as transaction:
        for program in (P, Q):
            (decision,) = answers_since(transaction, after_seq=0, program=program)
            assert decision.programs == (P, Q)
        assert answers_since(transaction, after_seq=0, program=R) == ()
        (settled,) = settled_since(transaction, NOW - timedelta(days=1))
        assert settled.programs == (P, Q)


def test_sole_program_refuses_none_and_several() -> None:
    assert sole_program((P,)) == P
    for programs in ((), (P, Q)):
        with pytest.raises(StoreRowError, match="one program"):
            sole_program(programs)
