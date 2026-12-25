"""On a joined machine every unserved entry point fails and writes nothing (D2)."""

from __future__ import annotations

import logging
from functools import partial
from pathlib import Path

import anyio
import pytest
from cf_fixtures import DEFAULT_WORKTREE, fake_cf_run
from mcp_server.presence_rig import (
    FAST,
    FakeClock,
    RecordingOutbound,
    eventually,
    make_connection,
    seed_member,
)
from ps_fakes import fake_ps

from amoeba import wiring
from amoeba.cli.main import EXIT_ERROR, main
from amoeba.client.client_file import ClientFile, write_client_file
from amoeba.config.home import StateLayout, state_layout
from amoeba.mcp.presence import PresenceDeps, PresenceState
from amoeba.mcp.presence_task import run_presence
from amoeba.wire.times import TICK_TIMES
from amoeba.wiring_door import steps_for

HUB = "hub.example:8443"


#: Files SQLite keeps beside the store only while a connection is open.
SQLITE_SIDECAR_SUFFIXES = ("-wal", "-shm")


def _join_files(layout: StateLayout) -> None:
    write_client_file(
        layout.client_file, ClientFile(address=HUB, machine="alpha", token="t")
    )
    layout.pinned_cert.write_text("a certificate", encoding="utf-8")


def _tree(root: Path) -> list[str]:
    return sorted(str(p.relative_to(root)) for p in root.rglob("*"))


@pytest.fixture
def joined_home() -> StateLayout:
    layout = state_layout()
    _join_files(layout)
    return layout


@pytest.mark.parametrize(
    "argv",
    [
        ["hub", "serve"],
        ["hub", "invite", "alpha"],
        ["hub", "list"],
        ["hub", "rm", "alpha"],
        ["hub", "backup"],
    ],
)
def test_each_hub_command_raises_local_store_closed_and_writes_nothing(
    joined_home: StateLayout, capsys: pytest.CaptureFixture[str], argv: list[str]
) -> None:
    before = _tree(joined_home.state_home)

    code = main(argv)

    assert code == EXIT_ERROR
    assert "LocalStoreClosedError" in capsys.readouterr().err
    assert _tree(joined_home.state_home) == before


def test_a_running_mcp_server_that_is_then_joined_ticks_on_the_door_and_writes_nothing(
    caplog: pytest.LogCaptureFixture,
) -> None:
    layout = state_layout()
    seed_member(layout.store_path)
    clock = FakeClock()
    deps = PresenceDeps(
        open_steps=lambda last, identity: steps_for(
            layout, last, lambda: FAST, TICK_TIMES, identity
        ),
        cf_run=fake_cf_run(DEFAULT_WORKTREE),
        clock=clock,
        after_deps=partial(wiring.default_deps, layout),
        ps_runner=fake_ps(),
    )
    state = PresenceState(started_at=clock())
    connection = make_connection(RecordingOutbound())
    connection.initialized.set()

    async def scenario() -> None:
        async def run() -> None:
            await run_presence(connection, state, deps)

        async with anyio.create_task_group() as group:
            group.start_soon(run)
            await eventually(lambda: state.member_id is not None, "the member resolved")
            _join_files(layout)
            # A local tick may still hold the store open (its -wal and -shm files);
            # snapshot once it has closed, so the tree compares what joining changed.
            await eventually(
                lambda: (
                    not any(
                        name.endswith(SQLITE_SIDECAR_SUFFIXES)
                        for name in _tree(layout.state_home)
                    )
                ),
                "the local tick to close the store",
            )
            before = _tree(layout.state_home)
            await eventually(
                lambda: any(
                    r.getMessage().startswith("tick failed:") for r in caplog.records
                ),
                "a tick to fail on the door",
            )
            assert _tree(layout.state_home) == before
            group.cancel_scope.cancel()

    with caplog.at_level(logging.INFO):
        anyio.run(scenario)

    assert not [r for r in caplog.records if "presence stopped" in r.getMessage()]


@pytest.mark.parametrize("action", ["invite", "list", "rm", "backup", "empty"])
def test_an_admin_command_on_a_client_says_to_run_it_on_the_hub(
    joined_home: StateLayout, capsys: pytest.CaptureFixture[str], action: str
) -> None:
    argv = ["hub", action, *(["alpha"] if action in ("invite", "rm") else [])]

    assert main(argv) == EXIT_ERROR

    err = capsys.readouterr().err
    assert f"docker exec amoeba-hub-1 amoeba hub {action}" in err
    assert "amoeba leave" not in err
