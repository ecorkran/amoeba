"""``scripts/update_live.py`` on a machine joined to a hub (slice 265, D5)."""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import pytest
import yaml
from update_live_support import (
    ALL_TOOLS,
    PREVIOUS,
    VERSION,
    FakeSteps,
    join_as,
    status_document,
    update_live,
)

from amoeba.cli.main import main as amoeba_main
from amoeba.client.hub_version import (
    HubAtVersion,
    HubVersionFailed,
    HubVersionOutcome,
    HubWithoutVersion,
    NotJoined,
)
from amoeba.config.home import config_path, store_path
from amoeba.wire.protocol import RefusalCode

MACHINE = "anemone"
ADDRESS = "hub.example:8443"
NEXT_VERSION = "0.2.9"


@dataclass
class JoinedSteps:
    """A joined machine's steps: ``amoeba list`` and ``status`` go to the hub, so no
    local store is opened by any of them."""

    hub: HubVersionOutcome = field(
        default_factory=lambda: HubAtVersion(ADDRESS, VERSION)
    )
    tools: set[str] = field(default_factory=lambda: set(ALL_TOOLS))
    migrate: Callable[[], None] = lambda: None
    installed: list[str] = field(default_factory=list[str])

    def steps(self) -> Any:
        return update_live.Steps(
            install=self.installed.append,
            migrate=self.migrate,
            cf_projects=set,
            list_tools=lambda: self.tools,
            status=lambda: status_document(MACHINE),
            hub_version=lambda: self.hub,
        )


def _killed() -> None:
    raise KeyboardInterrupt


def _contents(directory: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(directory.iterdir())}


def _joined_previous() -> str:
    record = update_live.backups_root() / update_live.JOINED_PREVIOUS_VERSION
    return record.read_text(encoding="utf-8").strip()


def _pre_join_set() -> Path:
    """A backup set taken before the machine joined."""
    old = update_live.backups_root() / "20261101T000000"
    old.mkdir(parents=True)
    (old / update_live.STORE_BACKUP).write_bytes(b"store")
    (old / update_live.CONFIG_BACKUP).write_bytes(b"config")
    (old / update_live.PREVIOUS_VERSION).write_bytes(b"0.1.0\n")
    return old


def _sets() -> list[str]:
    return [path.name for path in update_live.backup_sets()]


@pytest.fixture
def joined(amoeba_home: Path) -> Path:
    """A home that joined a hub and has no local store and no ``config.yaml``."""
    join_as(MACHINE)
    return amoeba_home


@pytest.fixture
def run_main(
    monkeypatch: pytest.MonkeyPatch,
) -> Callable[..., int]:
    """``main`` over ``fake``, from a checkout at ``version``, running the released
    ``amoeba init`` in this process. The installed tool reports the new version once
    an install has happened."""

    def run(command: str, fake: JoinedSteps, version: str = VERSION) -> int:
        monkeypatch.setattr(update_live, "PRODUCTION", fake.steps())
        monkeypatch.setattr(update_live, "check_checkout", lambda: version)
        monkeypatch.setattr(
            update_live,
            "installed_version",
            lambda: version if fake.installed else PREVIOUS,
        )
        monkeypatch.setattr(update_live, "running_servers", list)
        monkeypatch.setattr(update_live, "install_hooks", lambda: amoeba_main(["init"]))
        return update_live.main([command])

    return run


def test_an_update_neither_opens_nor_makes_a_store_or_a_config(
    joined: Path, run_main: Callable[..., int]
) -> None:
    assert not update_live.backups_root().exists()
    fake = JoinedSteps()

    assert run_main("update", fake) == 0

    assert fake.installed == [update_live.install_spec(VERSION)]
    assert not store_path().exists()
    assert not config_path().exists(), "`amoeba init` writes none on a joined machine"
    assert _joined_previous() == PREVIOUS
    assert update_live.recorded_version() == VERSION
    assert _sets() == []


def test_a_config_lacking_a_key_is_left_as_it_is(
    live: Path, run_main: Callable[..., int]
) -> None:
    document = yaml.safe_load(config_path().read_text(encoding="utf-8"))
    del document["prune_after_days"]
    config_path().write_text(yaml.safe_dump(document), encoding="utf-8")
    config_before = config_path().read_bytes()
    join_as(MACHINE)

    assert run_main("update", JoinedSteps()) == 0

    assert config_path().read_bytes() == config_before


def test_a_joined_machines_closed_local_store_is_not_read_back(
    live: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The hub holds its records: the store it handed over is not what was updated."""
    join_as(MACHINE)

    def never(*_: Any) -> Any:
        raise AssertionError("a joined machine's local store is not opened")

    monkeypatch.setattr(update_live, "check_store", never)
    monkeypatch.setattr(update_live, "member_count", never)
    monkeypatch.setattr(update_live.sqlite3, "connect", never)

    outcome = update_live.update_joined(VERSION, PREVIOUS, JoinedSteps().steps())

    assert outcome == HubAtVersion(ADDRESS, VERSION)


def test_a_backup_set_from_before_the_join_is_left_alone(joined: Path) -> None:
    old = _pre_join_set()
    before = _contents(old)

    update_live.update_joined(VERSION, PREVIOUS, JoinedSteps().steps())

    assert _sets() == [old.name]
    assert _contents(old) == before
    assert _joined_previous() == PREVIOUS


def test_a_second_update_goes_back_to_the_first_ones_version(
    joined: Path, run_main: Callable[..., int]
) -> None:
    assert run_main("update", JoinedSteps()) == 0
    assert run_main("update", JoinedSteps(), NEXT_VERSION) == 0

    assert _joined_previous() == VERSION
    assert update_live.recorded_version() == NEXT_VERSION


@pytest.mark.parametrize("record_before", [True, False])
def test_an_update_killed_after_its_install_keeps_the_previous_version_on_the_rerun(
    joined: Path, run_main: Callable[..., int], record_before: bool
) -> None:
    if record_before:
        update_live.backups_root().mkdir(parents=True)
        update_live.record_installed(PREVIOUS)
    installed: list[str] = []
    with pytest.raises(KeyboardInterrupt):
        run_main("update", JoinedSteps(migrate=_killed, installed=installed))

    assert run_main("update", JoinedSteps(installed=installed)) == 0

    assert _joined_previous() == PREVIOUS
    assert update_live.recorded_version() == VERSION


def test_a_failed_read_back_reinstalls_the_previous_version(
    joined: Path, run_main: Callable[..., int], capsys: pytest.CaptureFixture[str]
) -> None:
    fake = JoinedSteps(tools=set())

    assert run_main("update", fake) == 1

    assert fake.installed == [
        update_live.install_spec(VERSION),
        update_live.restore_spec(PREVIOUS),
    ]
    assert update_live.recorded_version() == PREVIOUS
    err = capsys.readouterr().err
    assert "tools differ" in err
    assert f"reinstalled {PREVIOUS}" in err
    assert "Update the hub first" not in err


def test_a_failed_reinstall_is_reported_with_the_failure_before_it(
    joined: Path,
) -> None:
    def install(spec: str) -> None:
        if spec == update_live.restore_spec(PREVIOUS):
            raise update_live.UpdateError("uv could not install it")

    steps = replace(JoinedSteps(tools=set()).steps(), install=install)

    with pytest.raises(update_live.UpdateError) as raised:
        update_live.update_joined(VERSION, PREVIOUS, steps)

    for part in ("tools differ", "uv could not install it", "version is unknown"):
        assert part in str(raised.value)


def test_a_failed_install_reinstalls_the_previous_version(joined: Path) -> None:
    installed: list[str] = []

    def install(spec: str) -> None:
        installed.append(spec)
        if spec == update_live.install_spec(VERSION):
            raise update_live.UpdateError("uv could not install: exit 1")

    steps = update_live.Steps(
        install=install,
        migrate=lambda: None,
        cf_projects=set,
        list_tools=lambda: ALL_TOOLS,
        status=lambda: status_document(MACHINE),
        hub_version=NotJoined,
    )

    with pytest.raises(update_live.UpdateError, match="uv could not install"):
        update_live.update_joined(VERSION, PREVIOUS, steps)

    assert installed[-1] == update_live.restore_spec(PREVIOUS)


def test_a_hub_that_refuses_the_new_door_version_is_updated_first(
    joined: Path, run_main: Callable[..., int], capsys: pytest.CaptureFixture[str]
) -> None:
    def refused() -> None:
        raise subprocess.CalledProcessError(1, ["amoeba", "list"])

    refusal = HubVersionFailed("the hub speaks door 1", RefusalCode.DOOR_VERSION)

    assert run_main("update", JoinedSteps(hub=refusal, migrate=refused)) == 1

    err = capsys.readouterr().err
    assert "Update the hub first" in err
    assert "the hub speaks door 1" in err
    for command in update_live.HUB_UPDATE_COMMANDS:
        assert command in err


@pytest.mark.parametrize(
    ("outcome", "line", "advised"),
    [
        (HubAtVersion(ADDRESS, VERSION), f"hub {ADDRESS}: {VERSION}", False),
        (HubAtVersion(ADDRESS, PREVIOUS), f"hub {ADDRESS}: {PREVIOUS}", True),
        (HubWithoutVersion(ADDRESS), f"hub {ADDRESS}: version unknown", True),
        (HubVersionFailed("no reply", None), "hub: no reply", False),
    ],
    ids=["same", "another", "no hub_version", "hello failed"],
)
def test_a_finished_update_prints_the_hubs_version(
    joined: Path,
    run_main: Callable[..., int],
    capsys: pytest.CaptureFixture[str],
    outcome: HubVersionOutcome,
    line: str,
    advised: bool,
) -> None:
    assert run_main("update", JoinedSteps(hub=outcome)) == 0

    out = capsys.readouterr().out
    assert f"updated to {VERSION}" in out
    assert line in out
    for command in update_live.HUB_UPDATE_COMMANDS:
        assert (command in out) is advised


def test_restore_reinstalls_the_previous_version_and_touches_nothing_else(
    live: Path, run_main: Callable[..., int]
) -> None:
    join_as(MACHINE)
    old = _pre_join_set()
    assert run_main("update", JoinedSteps()) == 0
    store_before = store_path().read_bytes()
    config_before = config_path().read_bytes()
    set_before = _contents(old)
    fake = JoinedSteps()

    assert run_main("restore", fake) == 0

    assert fake.installed == [update_live.restore_spec(PREVIOUS)]
    assert update_live.recorded_version() == PREVIOUS
    assert store_path().read_bytes() == store_before
    assert config_path().read_bytes() == config_before
    assert _contents(old) == set_before


def test_restore_with_no_joined_update_installs_nothing(
    joined: Path, run_main: Callable[..., int], capsys: pytest.CaptureFixture[str]
) -> None:
    fake = JoinedSteps()

    assert run_main("restore", fake) == 1

    assert fake.installed == []
    assert "there is no update to undo" in capsys.readouterr().err


def test_a_machine_not_joined_ignores_a_leftover_joined_previous_version(
    live: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    update_live.backups_root().mkdir(parents=True)
    leftover = update_live.backups_root() / update_live.JOINED_PREVIOUS_VERSION
    leftover.write_text("0.0.1\n", encoding="utf-8")
    fake = FakeSteps()
    monkeypatch.setattr(update_live, "PRODUCTION", fake.steps())
    monkeypatch.setattr(update_live, "check_checkout", lambda: VERSION)
    monkeypatch.setattr(update_live, "installed_version", lambda: PREVIOUS)
    monkeypatch.setattr(update_live, "running_servers", list)
    monkeypatch.setattr(update_live, "install_hooks", lambda: None)

    assert update_live.main(["update"]) == 0
    assert len(_sets()) == 1
    assert update_live.main(["restore"]) == 0

    assert fake.installed[-1] == update_live.restore_spec(PREVIOUS)
    assert leftover.read_text(encoding="utf-8") == "0.0.1\n"


def test_installed_version_is_the_first_line_of_a_joined_machines_output(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def two_lines(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        output = f"{VERSION}\nhub {ADDRESS}: {PREVIOUS}\n"
        return subprocess.CompletedProcess(command, 0, stdout=output)

    monkeypatch.setattr(update_live, "tool_command", str)
    monkeypatch.setattr(update_live.subprocess, "run", two_lines)

    assert update_live.installed_version() == VERSION


def test_the_production_hub_version_resolves_the_homes_when_it_is_called() -> None:
    assert update_live.PRODUCTION.hub_version() == NotJoined()
