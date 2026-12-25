"""``session_report`` through the door, from two machines (slice 381, D1, D2)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from operations.session_report_rig import CLIENT, agent_report, hook_report
from store.decision_support import CORE

from amoeba.store.models import Session
from amoeba.store.sessions import upsert_session
from amoeba.wire.protocol import HEADER_CLIENT_VERSION, DoneReply
from amoeba.wire.times import DOOR_VERSION
from hub.call_support import (
    ALPHA_TOKEN,
    BETA_TOKEN,
    NOW,
    HubRig,
    build_rig,
    result_of,
)

ALPHA_SESSION = "a" * 32
BETA_SESSION = "b" * 32
CONVERSATION = "afbf79d5-ff02-41e0-b2cf-785195a13f2e"
MACHINE_VERSIONS = (
    "SELECT client_version, door_version, last_called_at FROM machines "
    "WHERE name = 'alpha'"
)
REPORTS = "SELECT session_id, machine, state FROM session_reports ORDER BY report_id"


@pytest.fixture
def rig(tmp_path: Path) -> HubRig:
    """A hub with one live session on each machine, both with the client process
    ``CLIENT``."""
    built = build_rig(tmp_path)
    _seed(built, ALPHA_TOKEN, ALPHA_SESSION)
    _seed(built, BETA_TOKEN, BETA_SESSION)
    return built


def _seed(rig: HubRig, token: str, session_id: str) -> None:
    acting = rig.machine(token)
    assert acting is not None
    with rig.open_store() as store:
        store.act_as(acting)
        with store.write() as transaction:
            upsert_session(
                transaction,
                Session(
                    session_id=session_id,
                    member_id=CORE,
                    client="claude-code",
                    directory="/work/core",
                    started_at=NOW,
                    heartbeat_at=NOW,
                    push_confirmed_at=None,
                    client_version="0.2.3",
                    door_version=DOOR_VERSION,
                    client_process=CLIENT,
                ),
            )


def _outcome(rig: HubRig, document: dict[str, Any], token: str = ALPHA_TOKEN) -> object:
    reply = result_of(rig.call("session_report", document, token=token))
    assert isinstance(reply, DoneReply), reply
    return reply.result["outcome"]


def test_the_same_client_process_on_two_machines_is_two_sessions(rig: HubRig) -> None:
    assert _outcome(rig, hook_report("working"), ALPHA_TOKEN) == "recorded"
    assert _outcome(rig, hook_report("idle"), BETA_TOKEN) == "recorded"

    assert rig.rows(REPORTS) == [
        (ALPHA_SESSION, "alpha", "working"),
        (BETA_SESSION, "beta", "idle"),
    ]


def test_a_hooks_report_is_stored_with_its_conversation(rig: HubRig) -> None:
    _outcome(rig, hook_report(conversation=CONVERSATION))

    assert rig.rows("SELECT conversation_id FROM session_reports") == [(CONVERSATION,)]


def test_a_session_id_of_another_machine_is_no_session(rig: HubRig) -> None:
    document = agent_report(session_id=BETA_SESSION)

    assert _outcome(rig, document, ALPHA_TOKEN) == "no_session"

    assert rig.rows(REPORTS) == []


def test_a_report_touches_the_machines_time_but_not_its_versions(rig: HubRig) -> None:
    """A server still running from before an upgrade must not put its older version
    back on the machine's row (263 D6)."""
    rig.call("hello", {})
    before = rig.rows(MACHINE_VERSIONS)
    rig.advance(seconds=30)

    rig.call(
        "session_report",
        agent_report(session_id=ALPHA_SESSION),
        headers={HEADER_CLIENT_VERSION: "0.0.1"},
    )

    after = rig.rows(MACHINE_VERSIONS)
    assert after[0][:2] == before[0][:2]
    assert after[0][2] != before[0][2]


def test_a_report_keeps_no_result(rig: HubRig) -> None:
    _outcome(rig, hook_report())

    assert rig.rows("SELECT COUNT(*) FROM call_results") == [(0,)]
