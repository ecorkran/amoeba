"""The hub's call scope deletes expired view codes and sign-ins (slice 380, D8)."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import pytest

from amoeba.store.machines import hash_token
from amoeba.store.view_sign_ins import (
    CODE_LIFETIME,
    CodeFound,
    find_code,
    insert_code,
    insert_sign_in,
)
from amoeba.wire.protocol import DoneReply
from hub.call_support import ALPHA_TOKEN, NOW, HubRig, build_rig, result_of

HOURS = 3


@pytest.fixture
def rig(tmp_path: Path) -> HubRig:
    return build_rig(tmp_path)


def _seed_a_code_and_a_sign_in(rig: HubRig) -> None:
    machine = rig.machine(ALPHA_TOKEN)
    assert machine is not None
    with rig.open_store() as store:
        store.act_as(machine)
        with store.write() as transaction:
            insert_code(transaction, hash_token("a-code"), NOW)
            found = find_code(transaction, hash_token("a-code"), NOW)
            assert isinstance(found, CodeFound)
            insert_sign_in(
                transaction, hash_token("a-cookie"), found.owner_id, NOW, HOURS
            )


def _rows(rig: HubRig) -> tuple[int, int]:
    codes = rig.rows("SELECT COUNT(*) FROM view_codes")[0][0]
    sign_ins = rig.rows("SELECT COUNT(*) FROM view_sign_ins")[0][0]
    return int(str(codes)), int(str(sign_ins))


def _a_call(rig: HubRig) -> None:
    reply = result_of(rig.call("decisions", {}))
    assert isinstance(reply, DoneReply), reply


def test_a_call_keeps_a_code_and_a_sign_in_that_have_not_ended(rig: HubRig) -> None:
    _seed_a_code_and_a_sign_in(rig)
    rig.clock_now = NOW + CODE_LIFETIME - timedelta(seconds=1)

    _a_call(rig)

    assert _rows(rig) == (1, 1)


def test_a_call_after_a_codes_end_deletes_it_and_keeps_the_sign_in(
    rig: HubRig,
) -> None:
    _seed_a_code_and_a_sign_in(rig)
    rig.clock_now = NOW + CODE_LIFETIME

    _a_call(rig)

    assert _rows(rig) == (0, 1)


def test_a_call_after_a_sign_ins_end_deletes_both(rig: HubRig) -> None:
    _seed_a_code_and_a_sign_in(rig)
    rig.clock_now = NOW + timedelta(hours=HOURS)

    _a_call(rig)

    assert _rows(rig) == (0, 0)
