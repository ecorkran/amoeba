"""A machine's waiting join code (slice 270, D3)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from hub.call_support import machine_with_token

from amoeba.store.machine_invites import (
    clear_expired_invites,
    clear_invite,
    count_wrong_try,
    read_invite,
    set_invite,
    spend_invite,
)
from amoeba.store.machines import (
    hash_token,
    list_machines,
    machine_for_token,
    remove_machine,
    the_owner,
)
from amoeba.store.store import Store

NOW = datetime(2026, 12, 2, 10, 0, tzinfo=UTC)
ENDS = NOW + timedelta(minutes=10)
ALPHA = hash_token("alpha-token-one")
FIRST_KEY = b"\x01" * 32
SECOND_KEY = b"\x02" * 32


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    with Store.open(tmp_path / "amoeba.sqlite3") as opened:
        yield opened


def test_a_new_name_makes_a_machine_with_no_token_and_a_waiting_code(
    store: Store,
) -> None:
    with store.write() as tx:
        assert set_invite(tx, "alpha", FIRST_KEY, ENDS, NOW) is True
        owner = the_owner(tx)
        row = tx.execute("SELECT name, owner_id, token_hash FROM machines").fetchone()
        invite = read_invite(tx, "alpha")

    assert tuple(row) == ("alpha", owner, None)
    assert invite is not None
    assert (invite.key, invite.expires_at, invite.wrong_tries) == (FIRST_KEY, ENDS, 0)


def test_an_invite_for_a_machine_with_a_token_ends_the_token(store: Store) -> None:
    with store.write() as tx:
        machine_with_token(tx, "alpha", ALPHA, NOW)
        assert set_invite(tx, "alpha", FIRST_KEY, ENDS, NOW) is False
        assert machine_for_token(tx, ALPHA) is None
        invite = read_invite(tx, "alpha")

    assert invite is not None and invite.key == FIRST_KEY


def test_a_second_invite_leaves_no_token_and_only_the_second_key(
    store: Store,
) -> None:
    with store.write() as tx:
        set_invite(tx, "alpha", FIRST_KEY, ENDS, NOW)
        count_wrong_try(tx, "alpha")
        later = ENDS + timedelta(minutes=1)
        assert set_invite(tx, "alpha", SECOND_KEY, later, NOW) is False
        invite = read_invite(tx, "alpha")
        count = tx.execute("SELECT COUNT(*) FROM machines").fetchone()[0]
        token = tx.execute("SELECT token_hash FROM machines").fetchone()[0]

    assert invite is not None
    assert (invite.key, invite.expires_at, invite.wrong_tries) == (SECOND_KEY, later, 0)
    assert (count, token) == (1, None)


def test_reading_an_unknown_machine_and_one_with_no_code(store: Store) -> None:
    with store.write() as tx:
        machine_with_token(tx, "alpha", ALPHA, NOW)
        assert read_invite(tx, "nobody") is None
        invite = read_invite(tx, "alpha")

    assert invite is not None
    assert (invite.key, invite.expires_at, invite.wrong_tries) == (None, None, 0)


def test_wrong_tries_are_counted(store: Store) -> None:
    with store.write() as tx:
        set_invite(tx, "alpha", FIRST_KEY, ENDS, NOW)
        counts = [count_wrong_try(tx, "alpha") for _ in range(3)]

    assert counts == [1, 2, 3]


def test_clearing_ends_the_code_and_the_tries(store: Store) -> None:
    with store.write() as tx:
        set_invite(tx, "alpha", FIRST_KEY, ENDS, NOW)
        count_wrong_try(tx, "alpha")
        clear_invite(tx, "alpha")
        invite = read_invite(tx, "alpha")

    assert invite is not None
    assert (invite.key, invite.expires_at, invite.wrong_tries) == (None, None, 0)


def test_sweeping_clears_only_the_codes_whose_time_has_passed(store: Store) -> None:
    with store.write() as tx:
        set_invite(tx, "alpha", FIRST_KEY, ENDS, NOW)
        set_invite(tx, "beta", SECOND_KEY, ENDS + timedelta(minutes=5), NOW)
        count_wrong_try(tx, "alpha")
        clear_expired_invites(tx, ENDS - timedelta(seconds=1))
        before = read_invite(tx, "alpha")
        clear_expired_invites(tx, ENDS)
        alpha = read_invite(tx, "alpha")
        beta = read_invite(tx, "beta")

    assert before is not None
    assert before.key == FIRST_KEY
    assert alpha is not None
    assert (alpha.key, alpha.expires_at, alpha.wrong_tries) == (None, None, 0)
    assert beta is not None
    assert beta.key == SECOND_KEY


def test_spending_sets_the_hash_and_clears_all_three_columns(store: Store) -> None:
    with store.write() as tx:
        set_invite(tx, "alpha", FIRST_KEY, ENDS, NOW)
        count_wrong_try(tx, "alpha")
        spend_invite(tx, "alpha", ALPHA)
        invite = read_invite(tx, "alpha")
        machine = machine_for_token(tx, ALPHA)

    assert machine is not None
    assert invite is not None
    assert (invite.key, invite.expires_at, invite.wrong_tries) == (None, None, 0)


def test_the_listing_shows_the_end_time_only_while_the_key_is_set(
    store: Store,
) -> None:
    with store.write() as tx:
        set_invite(tx, "alpha", FIRST_KEY, ENDS, NOW)
        waiting = list_machines(tx)[0].code_expires_at
        clear_invite(tx, "alpha")
        cleared = list_machines(tx)[0].code_expires_at

    assert waiting == ENDS
    assert cleared is None


def test_removing_a_machine_deletes_a_waiting_code_with_it(store: Store) -> None:
    with store.write() as tx:
        set_invite(tx, "alpha", FIRST_KEY, ENDS, NOW)
        assert remove_machine(tx, "alpha", NOW) is True
        assert read_invite(tx, "alpha") is None
        left = tx.execute("SELECT COUNT(*) FROM machines").fetchone()[0]

    assert left == 0
