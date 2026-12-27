"""The way a call goes is decided on every call (slice 266, D1): a client file that
appears between two calls sends the second through the door, and one that goes away
sends the next to the local store. The tick's appearing file is in
``test_session_door``."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import anyio
import pytest
from mcp_server.presence_rig import (
    PEER,
    FakeClock,
    RecordingOutbound,
    deliver,
    eventually,
    member_state,
    seed_member,
)
from user_configs import example_config_text

from amoeba import wiring, wiring_door, wiring_pause
from amoeba.client.errors import ClientFileError
from amoeba.config.home import config_path, state_layout
from amoeba.operations.names import Door, OperationName
from amoeba.operations.store_steps import Way
from amoeba.store.vocabulary import DeliveryEvent
from amoeba.wiring_steps import LastReply
from hub.in_process_hub import InProcessHub
from hub.join_support import code_reader
from hub.session_door_support import (
    QUIET_SECONDS,
    deps,
    events,
    join,
    serving_hub,
    ticking,
)


@pytest.fixture(autouse=True)
def _config() -> None:
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(example_config_text(), encoding="utf-8")


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with serving_hub(tmp_path) as serving:
        yield serving


def _join_beside_the_local_store(hub: InProcessHub) -> None:
    wiring_door.join(
        hub.address, "alpha", code_reader(hub, "alpha"), set_aside_local=True
    )


def _no_config() -> Any:
    raise AssertionError("picking the way loads no config")


def test_invoke_goes_the_way_the_machine_is_on_each_call(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    went: list[Way] = []
    real_call, real_place = wiring_door.call, wiring.place_served

    def through_the_door(*args: Any, **kwargs: Any) -> Any:
        went.append(Way.DOOR)
        return real_call(*args, **kwargs)

    def on_the_local_store(*args: Any, **kwargs: Any) -> Any:
        went.append(Way.LOCAL)
        return real_place(*args, **kwargs)

    monkeypatch.setattr(wiring_door, "call", through_the_door)
    monkeypatch.setattr(wiring, "place_served", on_the_local_store)

    def decisions() -> None:
        wiring.invoke(OperationName.DECISIONS, {}, tmp_path, Door.CLI, after_step=False)

    decisions()
    _join_beside_the_local_store(hub)
    decisions()
    wiring_door.leave()
    decisions()

    assert went == [Way.LOCAL, Way.DOOR, Way.LOCAL]


def test_steps_for_picks_the_way_the_machine_is_on_each_time(
    hub: InProcessHub,
) -> None:
    layout = state_layout()
    picked: list[Way] = []

    def pick() -> None:
        with wiring_door.steps_for(layout, LastReply(), _no_config) as steps:
            picked.append(steps.way)

    pick()
    _join_beside_the_local_store(hub)
    pick()
    wiring_door.leave()
    pick()

    assert picked == [Way.LOCAL, Way.DOOR, Way.LOCAL]


def test_handle_pause_picks_the_way_the_machine_is_on_each_time(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    layout = state_layout()
    handled: list[Way] = []

    def record(steps: Any, *_arguments: object) -> None:
        handled.append(steps.way)

    monkeypatch.setattr(wiring_pause, "handle_pause_with", record)

    def handle() -> None:
        wiring_pause.handle_pause_in(
            layout,
            _no_config,
            "run-1",
            directory=tmp_path,
            deps=wiring.default_deps(layout),
        )

    handle()
    _join_beside_the_local_store(hub)
    handle()
    wiring_door.leave()
    handle()

    assert handled == [Way.LOCAL, Way.DOOR, Way.LOCAL]


def test_a_client_file_going_away_before_a_pause_registers_is_a_client_file_error(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    layout = state_layout()
    join(hub)

    def leave_then_register(*arguments: Any) -> None:
        register = arguments[-1]
        layout.client_file.unlink()
        register(tmp_path)

    monkeypatch.setattr(wiring_pause, "handle_pause_with", leave_then_register)

    with pytest.raises(ClientFileError, match=re.escape(str(layout.client_file))):
        wiring_pause.handle_pause_in(
            layout,
            _no_config,
            "run-1",
            directory=tmp_path,
            deps=wiring.default_deps(layout),
        )

    assert not layout.store_path.exists()


def test_a_client_file_going_away_between_two_ticks_is_a_new_baseline_with_no_event(
    hub: InProcessHub, tmp_path: Path
) -> None:
    layout = state_layout()
    seed_member(layout.store_path)
    seed_member(layout.store_path, PEER)
    # One delivery waits locally and none on the hub: without a new baseline the
    # higher local number would read as a rise.
    deliver(layout.store_path, message="waiting-locally")
    join(hub)
    clock = FakeClock()
    state = member_state(clock, tmp_path)
    outbound = RecordingOutbound()

    async def scenario() -> None:
        await eventually(lambda: state.way is Way.DOOR, "a tick on the door")
        assert state.last_seen == 0
        layout.client_file.unlink()
        await eventually(lambda: state.way is Way.LOCAL, "a tick on the local store")
        await anyio.sleep(QUIET_SECONDS)
        assert events(outbound) == []
        assert state.last_seen == 1
        deliver(layout.store_path, DeliveryEvent.SENT, message="after-the-baseline")
        await eventually(lambda: bool(events(outbound)), "an event after it")

    anyio.run(ticking, deps(clock), state, outbound, scenario)

    assert len(events(outbound)) == 1


def test_a_client_file_that_does_not_load_fails_the_pick_and_opens_no_local_store(
    tmp_path: Path,
) -> None:
    layout = state_layout()
    layout.client_file.parent.mkdir(parents=True, exist_ok=True)
    layout.client_file.write_text("not a client file", encoding="utf-8")

    with (
        pytest.raises(ClientFileError),
        wiring_door.steps_for(layout, LastReply(), _no_config),
    ):
        pytest.fail("steps were picked from a client file that does not load")

    assert not layout.store_path.exists()
