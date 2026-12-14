"""`amoeba adopt` refused: each leaves no new file and the store's rows as they were
(slice 264, D1, D8)."""

from __future__ import annotations

import errno
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path

import pytest
from laptop_home import LaptopHome, make_laptop_home
from store.relocate_support import seed_store
from store_open import open_local_store

from amoeba import wiring_adopt
from amoeba.cli.main import EXIT_ERROR, EXIT_REJECTED
from amoeba.client.client_file import ClientFile, write_client_file
from amoeba.client.join import code_used_sentence
from amoeba.hub.adoption import adoption_paths
from amoeba.operations.local_store import LAST_RELEASE_THAT_MOVES_STATE
from amoeba.store.machines import write_closed_mark
from amoeba.store.vocabulary import ClosedMarkReason
from amoeba.wire.protocol import RefusalCode
from hub.adopt_support import LAPTOP_MACHINE, adopt_json, hub_counts, tree_of
from hub.call_support import NOW
from hub.in_process_hub import InProcessHub
from hub.join_support import code_for

MARKED_HUB = "marked.example:8443"


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> LaptopHome:
    return make_laptop_home(tmp_path, monkeypatch)


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path / "hub", seeded=False) as running:
        yield running


def _nothing_changed(
    home: LaptopHome, amoeba_home: Path, files: list[str], counts: dict[str, int]
) -> None:
    """No file made (no copy, no client file, no certificate) and the rows as they
    were."""
    assert tree_of(amoeba_home) == files
    assert not home.layout.adoption_copy.exists()
    assert home.counts() == counts


def _rejected(capsys: pytest.CaptureFixture[str], hub: InProcessHub, code: str) -> str:
    exit_code, document, _err = adopt_json(capsys, hub)
    assert exit_code == EXIT_REJECTED, document
    assert document["outcome"] == "rejected"
    assert document["code"] == code
    return str(document["message"])


def test_a_hub_holding_a_member_is_refused_before_the_store_is_opened(
    home: LaptopHome,
    tmp_path: Path,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    files, counts = tree_of(amoeba_home), home.counts()
    modified = home.store_path.stat().st_mtime_ns
    with InProcessHub(tmp_path / "full-hub", seeded=True) as full:
        message = _rejected(capsys, full, RefusalCode.HUB_NOT_EMPTY.value)

    assert "programs" in message
    assert "--set-aside-local" in message
    assert "amoeba hub empty --yes" in message
    assert message.endswith(code_used_sentence(LAPTOP_MACHINE))
    _nothing_changed(home, amoeba_home, files, counts)
    assert home.store_path.stat().st_mtime_ns == modified
    assert home.cf_calls() == []


def test_a_joined_home_is_already_joined(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_client_file(
        home.layout.client_file,
        ClientFile(address=MARKED_HUB, machine=LAPTOP_MACHINE, token="t"),
    )
    files, counts = tree_of(amoeba_home), home.counts()

    message = _rejected(capsys, hub, "already_joined")

    assert MARKED_HUB in message
    assert "amoeba leave" in message
    # The laptop's own rejection comes before the exchange: no code was used.
    assert "The code was used" not in message
    _nothing_changed(home, amoeba_home, files, counts)


def test_no_store_is_no_store_and_names_join(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    home.store_path.unlink()
    files = tree_of(amoeba_home)

    message = _rejected(capsys, hub, "no_store")

    assert "amoeba join" in message
    assert tree_of(amoeba_home) == files


def test_only_a_pre_228_store_is_refused_before_the_hub_is_called(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    old_store = seed_store(tmp_path / "old")
    home.store_path.unlink()
    layout = replace(home.layout, old_store=old_store)
    monkeypatch.setattr(wiring_adopt, "state_layout", lambda: layout)
    files = tree_of(amoeba_home)

    code, _document, err = adopt_json(capsys, hub)

    assert code == EXIT_ERROR
    assert str(old_store) in err
    assert LAST_RELEASE_THAT_MOVES_STATE in err
    assert tree_of(amoeba_home) == files
    _hub_never_called(home, hub)


def test_a_set_aside_store_is_named_and_leave_puts_it_back(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    aside = home.store_path.with_name(
        f"{home.store_path.name}.set-aside-20261101T000000Z"
    )
    home.store_path.rename(aside)
    files = tree_of(amoeba_home)

    message = _rejected(capsys, hub, "no_store")

    assert str(aside) in message
    assert "amoeba leave" in message
    assert tree_of(amoeba_home) == files


def test_a_marked_store_is_store_closed_and_names_the_hub_and_both_commands(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    with open_local_store(home.store_path) as store, store.write() as transaction:
        write_closed_mark(transaction, MARKED_HUB, NOW, ClosedMarkReason.HANDED_OVER)
    files, counts = tree_of(amoeba_home), home.counts()

    message = _rejected(capsys, hub, "store_closed")

    assert MARKED_HUB in message
    assert "amoeba join <address> --id <machine> --set-aside-local" in message
    assert "amoeba leave" in message
    _nothing_changed(home, amoeba_home, files, counts)


def test_a_hub_home_fails_with_hub_home_error_and_exit_3(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    home.layout.hub_file.write_text("bind: 127.0.0.1\n", encoding="utf-8")
    files, counts = tree_of(amoeba_home), home.counts()

    code, _document, err = adopt_json(capsys, hub)

    assert code == EXIT_ERROR
    assert "HubHomeError" in err
    _nothing_changed(home, amoeba_home, files, counts)


def test_a_hub_on_another_schema_is_schema_differs(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("amoeba.hub.adoption.EXPECTED_SCHEMA_VERSION", 99)
    files, counts = tree_of(amoeba_home), home.counts()

    message = _rejected(capsys, hub, RefusalCode.SCHEMA_DIFFERS.value)

    assert "99" in message
    assert message.endswith(code_used_sentence(LAPTOP_MACHINE))
    _nothing_changed(home, amoeba_home, files, counts)
    assert hub_counts(hub) == dict.fromkeys(hub_counts(hub), 0)


# --- errors that stop `adopt` as exit 3 -----------------------------------------


def _hub_never_called(home: LaptopHome, hub: InProcessHub) -> None:
    assert not home.layout.pinned_cert.exists()
    assert not adoption_paths(hub.rig.layout).config_path.exists()
    # `hello` and every call after it touch the machine's last-call time.
    assert hub.rig.rows("SELECT last_called_at FROM machines") == [(None,), (None,)]


def test_a_wrong_code_is_exit_3_with_the_hubs_one_message_and_nothing_changed(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    files, counts = tree_of(amoeba_home), home.counts()
    code_for(hub, LAPTOP_MACHINE)
    words = [hub.address, "--id", LAPTOP_MACHINE, "--code", "00000000"]

    code, _document, err = adopt_json(capsys, hub, words)

    assert code == EXIT_ERROR
    assert "HubRefusedError" in err
    assert RefusalCode.JOIN_REFUSED.value in err
    _nothing_changed(home, amoeba_home, files, counts)
    assert hub_counts(hub) == dict.fromkeys(hub_counts(hub), 0)


def test_no_local_config_is_exit_3_and_the_hub_is_never_called(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    home.config.unlink()
    files = tree_of(amoeba_home)

    code, _document, err = adopt_json(capsys, hub)

    assert code == EXIT_ERROR
    assert "error: no config at" in err
    assert "ConfigError" not in err
    assert "amoeba init" in err
    assert tree_of(amoeba_home) == files
    _hub_never_called(home, hub)


def test_a_local_config_that_does_not_load_is_exit_3_and_the_hub_is_never_called(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    home.config.write_text("not_a_key: 1\n", encoding="utf-8")
    files = tree_of(amoeba_home)

    code, _document, err = adopt_json(capsys, hub)

    assert code == EXIT_ERROR
    assert "ConfigError" in err
    assert tree_of(amoeba_home) == files
    _hub_never_called(home, hub)


def test_a_laptop_side_copy_that_fails_is_exit_3_naming_the_copy_and_marks_nothing(
    home: LaptopHome,
    hub: InProcessHub,
    amoeba_home: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _disk_full(_old: Path, _new: Path) -> None:
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr("amoeba.operations.adopt_local.backup_store", _disk_full)
    files, counts = tree_of(amoeba_home), home.counts()

    code, _document, err = adopt_json(capsys, hub)

    assert code == EXIT_ERROR
    assert "AdoptStoreError" in err
    assert str(home.layout.adoption_copy) in err
    _nothing_changed(home, amoeba_home, files, counts)
    # Nothing is marked: a local write works.
    with open_local_store(home.store_path) as store, store.write() as transaction:
        transaction.execute("UPDATE programs SET updated_at = updated_at")
    assert hub_counts(hub) == dict.fromkeys(hub_counts(hub), 0)
