"""``adopt_begin``: the hub's early refusal and its config write (slice 264, D2)."""

from __future__ import annotations

import stat
from pathlib import Path

import pytest

from amoeba.config.starter import starter_text
from amoeba.hub.adoption import adoption_paths
from amoeba.store.machines import write_closed_mark
from amoeba.store.migrations import EXPECTED_SCHEMA_VERSION
from amoeba.store.vocabulary import ClosedMarkReason
from amoeba.wire.protocol import (
    ADOPT_BEGIN_CALL,
    AdoptBeginDocument,
    AdoptConfig,
    DoneReply,
    RefusalCode,
    RefusedReply,
)
from hub.call_support import BETA_TOKEN, NOW, HubRig, build_rig, result_of

CONFIG_TEXT = starter_text()
OTHER_TEXT = f"{CONFIG_TEXT}\n# edited on the laptop\n"


@pytest.fixture
def rig(tmp_path: Path) -> HubRig:
    return build_rig(tmp_path, seeded=False)


def _config_path(rig: HubRig) -> Path:
    return adoption_paths(rig.layout).config_path


def _document(
    config: str = CONFIG_TEXT, schema_version: int = EXPECTED_SCHEMA_VERSION
) -> dict[str, object]:
    return AdoptBeginDocument(schema_version=schema_version, config=config).model_dump()


def _begin(rig: HubRig, document: object | None = None) -> DoneReply | RefusedReply:
    reply = rig.call(ADOPT_BEGIN_CALL, _document() if document is None else document)
    return result_of(reply)


def _refused(rig: HubRig, code: RefusalCode, document: object | None = None) -> str:
    result = _begin(rig, document)
    assert isinstance(result, RefusedReply), result
    assert result.code is code, result
    return result.message


def _config_outcome(result: DoneReply | RefusedReply) -> object:
    assert isinstance(result, DoneReply), result
    assert result.result["outcome"] == "ready"
    return result.result["config"]


def _kept_results(rig: HubRig) -> int:
    count = rig.rows("SELECT COUNT(*) FROM call_results")[0][0]
    assert isinstance(count, int)
    return count


def _make_hub_hold_a_member(rig: HubRig) -> None:
    with rig.open_store() as store:
        machine = rig.machine(BETA_TOKEN)
        assert machine is not None
        store.act_as(machine)
        with store.write() as transaction:
            owner = transaction.acting("programs").owner_id
            transaction.execute(
                "INSERT INTO programs (program_id, registered_at, updated_at, "
                "owner_id) VALUES ('p', 't', 't', ?)",
                (owner,),
            )
            transaction.execute(
                "INSERT INTO members (project_id, program_id, rules_paths, "
                "authorize_allow, authorize_deny, registered_at, updated_at, name, "
                "owner_id) VALUES ('m1', 'p', '[]', '[]', '[]', 't', 't', 'm', ?)",
                (owner,),
            )


def test_a_hub_with_no_config_gets_the_laptops_then_says_same_then_replaced(
    rig: HubRig,
) -> None:
    path = _config_path(rig)
    assert not path.exists()

    assert _config_outcome(_begin(rig)) == AdoptConfig.WRITTEN.value
    assert path.read_text(encoding="utf-8") == CONFIG_TEXT
    assert stat.S_IMODE(path.stat().st_mode) == 0o600

    before = path.stat().st_mtime_ns
    assert _config_outcome(_begin(rig)) == AdoptConfig.SAME.value
    assert path.stat().st_mtime_ns == before

    assert _config_outcome(_begin(rig, _document(OTHER_TEXT))) == (
        AdoptConfig.REPLACED.value
    )
    assert path.read_text(encoding="utf-8") == OTHER_TEXT
    assert _kept_results(rig) == 0


def test_a_hub_with_a_member_is_refused_naming_the_tables_and_both_ways_on(
    rig: HubRig,
) -> None:
    _make_hub_hold_a_member(rig)

    message = _refused(rig, RefusalCode.HUB_NOT_EMPTY)

    assert "programs (1)" in message
    assert "members (1)" in message
    assert "amoeba join <address> --id <machine> --set-aside-local" in message
    assert "amoeba hub empty --yes" in message
    assert not _config_path(rig).exists()
    assert _kept_results(rig) == 0


def test_the_hubs_own_tables_do_not_make_it_non_empty(rig: HubRig) -> None:
    # A session needs a member, so it is the hub's other tables that are checked here:
    # the machines (two invited), the call touching `last_called_at`, and a run report.
    with rig.open_store() as store:
        machine = rig.machine(BETA_TOKEN)
        assert machine is not None
        store.act_as(machine)
        with store.write() as transaction:
            transaction.execute(
                "INSERT INTO machine_runs (machine_id, owner_id, reported_at, "
                "document) VALUES (?, ?, 't', '{}')",
                (machine.machine_id, machine.owner_id),
            )

    assert _config_outcome(_begin(rig)) == AdoptConfig.WRITTEN.value


def test_another_schema_is_refused_with_both_versions_and_the_side_to_upgrade(
    rig: HubRig,
) -> None:
    behind = _refused(
        rig,
        RefusalCode.SCHEMA_DIFFERS,
        _document(schema_version=EXPECTED_SCHEMA_VERSION - 1),
    )
    ahead = _refused(
        rig,
        RefusalCode.SCHEMA_DIFFERS,
        _document(schema_version=EXPECTED_SCHEMA_VERSION + 1),
    )

    assert f"schema {EXPECTED_SCHEMA_VERSION - 1}" in behind
    assert f"hub's is at {EXPECTED_SCHEMA_VERSION}" in behind
    assert "upgrade amoeba-ai on the laptop" in behind
    assert f"schema {EXPECTED_SCHEMA_VERSION + 1}" in ahead
    assert "upgrade amoeba-ai on the hub" in ahead
    assert not _config_path(rig).exists()
    assert _kept_results(rig) == 0


def test_a_config_that_does_not_load_is_a_hub_error_with_the_loaders_text(
    rig: HubRig,
) -> None:
    message = _refused(rig, RefusalCode.HUB_ERROR, _document("not_a_key: [\n"))

    assert str(_config_path(rig)) in message
    assert not _config_path(rig).exists()
    assert _kept_results(rig) == 0


def test_an_unwritable_config_directory_is_a_hub_error_naming_the_path(
    rig: HubRig,
) -> None:
    directory = _config_path(rig).parent
    directory.mkdir(parents=True)
    directory.chmod(0o500)
    try:
        message = _refused(rig, RefusalCode.HUB_ERROR)
    finally:
        directory.chmod(0o700)

    assert str(_config_path(rig)) in message
    assert _kept_results(rig) == 0


def test_a_document_with_an_extra_field_is_malformed(rig: HubRig) -> None:
    _refused(
        rig,
        RefusalCode.MALFORMED_CALL,
        {**_document(), "surprise": True},
    )
    _refused(rig, RefusalCode.MALFORMED_CALL, {"schema_version": "x", "config": ""})
    assert _kept_results(rig) == 0


def test_a_loading_mark_refuses_the_call_with_the_loading_text(rig: HubRig) -> None:
    with rig.open_store() as store, store.write() as transaction:
        write_closed_mark(transaction, "x:1", NOW, ClosedMarkReason.LOADING)

    message = _refused(rig, RefusalCode.HUB_ERROR)

    assert "adoption is loading" in message
    assert not _config_path(rig).exists()
    assert _kept_results(rig) == 0
