"""``view_code`` and ``view_sign_out_all`` through the door (slice 380, D2, D8)."""

from __future__ import annotations

from pathlib import Path

import pytest

from amoeba.config.user_config import ConfigError, UserConfig
from amoeba.store.machines import hash_token
from amoeba.wire.protocol import DoneReply, RefusalCode, RefusedReply
from hub.call_support import HubRig, build_rig, result_of


@pytest.fixture
def rig(tmp_path: Path) -> HubRig:
    return build_rig(tmp_path)


def _done(rig: HubRig, name: str, call_id: str) -> DoneReply:
    parsed = result_of(rig.call(name, {}, call_id=call_id))
    assert isinstance(parsed, DoneReply), parsed
    return parsed


def test_a_repeated_view_code_makes_a_second_code_and_keeps_no_result(
    rig: HubRig,
) -> None:
    first = _done(rig, "view_code", "same")
    again = _done(rig, "view_code", "same")

    codes = [str(first.result["code"]), str(again.result["code"])]
    assert codes[0] != codes[1]
    assert rig.rows("SELECT COUNT(*) FROM call_results") == [(0,)]
    assert sorted(
        str(row[0]) for row in rig.rows("SELECT code_hash FROM view_codes")
    ) == (sorted(hash_token(code) for code in codes))
    assert all(code not in str(rig.rows("SELECT * FROM view_codes")) for code in codes)


def test_view_sign_out_all_empties_the_codes_and_replies_with_the_count(
    rig: HubRig,
) -> None:
    _done(rig, "view_code", "c1")

    done = _done(rig, "view_sign_out_all", "c2")

    assert done.result["signed_out"] == 0
    assert rig.rows("SELECT COUNT(*) FROM view_codes") == [(0,)]


def test_a_config_that_cannot_load_refuses_view_code_naming_the_key(
    rig: HubRig,
) -> None:
    def broken() -> UserConfig:
        raise ConfigError("config.yaml: view_sign_in_hours: not a number")

    rig.config = broken

    refused = result_of(rig.call("view_code", {}))

    assert isinstance(refused, RefusedReply)
    assert refused.code is RefusalCode.HUB_ERROR
    assert "view_sign_in_hours" in refused.message
    assert rig.rows("SELECT COUNT(*) FROM view_codes") == [(0,)]
