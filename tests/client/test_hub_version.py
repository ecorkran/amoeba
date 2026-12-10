"""``client.hub_version`` against the in-process hub (slice 265, D4)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from hub.in_process_hub import InProcessHub
from hub.join_support import client_layout
from hub_version_support import FAILURES, answer_without_a_version, join_this_home

from amoeba.client.hub_version import (
    HubAtVersion,
    HubVersionFailed,
    HubVersionOutcome,
    HubWithoutVersion,
    NotJoined,
    hub_version,
    hub_version_line,
)
from amoeba.program_version import program_version

THIS = "9.9.9"


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path / "hub") as running:
        yield running


def _ask() -> HubVersionOutcome:
    layout = client_layout()
    return hub_version(layout.client_file, layout.pinned_cert)


def test_a_hub_that_names_its_version(hub: InProcessHub) -> None:
    join_this_home(hub)

    outcome = _ask()

    assert outcome == HubAtVersion(hub.address, program_version())
    assert hub_version_line(outcome, THIS) == (
        f"hub {hub.address}: {program_version()}"
    )


def test_a_hub_that_names_no_version(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    join_this_home(hub)
    answer_without_a_version(monkeypatch)

    outcome = _ask()

    assert outcome == HubWithoutVersion(hub.address)
    assert hub_version_line(outcome, THIS) == (
        f"hub {hub.address}: version unknown (older than {THIS})"
    )


@pytest.mark.parametrize("failure", FAILURES)
def test_a_failure_is_a_value_with_the_errors_message(
    failure: str, hub: InProcessHub
) -> None:
    cause, words, code = FAILURES[failure]
    join_this_home(hub)
    cause(hub)

    outcome = _ask()

    assert isinstance(outcome, HubVersionFailed)
    assert words in outcome.message
    assert outcome.code is code
    assert hub_version_line(outcome, THIS) == f"hub: {outcome.message}"


def test_a_home_with_no_client_file_is_not_joined() -> None:
    outcome = _ask()

    assert outcome == NotJoined()
    assert hub_version_line(outcome, THIS) is None
