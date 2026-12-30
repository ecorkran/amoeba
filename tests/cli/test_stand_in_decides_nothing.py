"""``amoeba stand-in`` when it decides nothing, and its times (slice 320, D2, D3)."""

from __future__ import annotations

import os
import subprocess
from collections.abc import Sequence
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from cf_fixtures import fake_cf_run
from claude_stub import Rule, install_claude, judged
from hub.in_process_hub import InProcessHub
from hub.session_door_support import join, serving_hub
from transcript_entries import TEXT, pm_prompt

from amoeba.cli import stand_in_command
from amoeba.cli.stand_in_case import SPARE_SECONDS, STAND_IN_TIMEOUT
from amoeba.cli.stand_in_command import StandInError
from amoeba.client.errors import HubUnreachableError
from amoeba.config.home import state_layout
from amoeba.config.user_config import MAX_JUDGE_TURN_SECONDS
from amoeba.operations.local_store import open_state_store
from amoeba.operations.stand_in_reply import ModelReply
from amoeba.operations.steps.models_cases import CASE_SETTLE
from amoeba.operations.store_steps import LocalSteps
from amoeba.store.case_values import CaseReason, CaseState
from amoeba.wire.times import TICK_BOUND_SECONDS
from cli.report_turn_support import SpawnedReports
from cli.stand_in_support import (
    COST_USD,
    HANDOFF,
    NO_PROJECT,
    SECONDS,
    SETTLES,
    Stop,
    asked,
    cases,
    configure,
    own_reason,
    reason_in,
    sent_back,
    session_input,
    stub_check,
    stub_model,
)


@pytest.fixture
def hub(tmp_path: Path) -> Any:
    with serving_hub(tmp_path / "hub") as running:
        join(running)
        yield running


def _hub_case(hub: InProcessHub) -> tuple[object, ...]:
    [row] = hub.rig.rows("SELECT state, reason FROM cases")
    return row


def _decided_nothing(ended: tuple[int, str, str]) -> bool:
    code, out, err = ended
    assert err.startswith("amoeba stand-in: decided nothing: ")
    assert len(err.splitlines()) == 1
    assert HANDOFF not in err
    return (code, out) == (1, "")


@pytest.mark.parametrize(
    "reply",
    [
        "The user said: marked",
        '{"verdict": "settled", "text": "marked"',
        '{"verdict": "settled", "text": "marked" "x"}',
        '{"verdict": "marked", "text": "x"}',
        '{"verdict": "settled", "text": "", "why": "marked"}',
    ],
)
def test_a_reply_that_cannot_be_read_is_quoted_nowhere(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, reply: str
) -> None:
    install_claude(tmp_path / "stub", monkeypatch, Rule(judged(result=reply)))

    code, out, err = stop(asked(tmp_path))

    assert (code, out) == (1, "")
    assert err.startswith("amoeba stand-in: ")
    [case] = cases()
    assert case.status.reason is CaseReason.MODEL_FAILED
    assert "marked" not in err + repr(case)


def test_a_hub_that_is_away_at_the_opening_asks_no_model(
    hub: InProcessHub, stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    model = stub_model(monkeypatch, SETTLES)
    hub.stop()
    spawned = SpawnedReports()

    assert _decided_nothing(stop(asked(tmp_path), spawner=spawned))
    assert model.prompts == []
    assert spawned.said() == [("waiting", HANDOFF)]


def test_a_hub_that_is_away_at_the_settling_gives_no_decision(
    hub: InProcessHub, stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def hub_goes(*_asked: object, **_limits: object) -> ModelReply:
        hub.stop()
        return ModelReply(SETTLES, COST_USD, SECONDS)

    stub_check(monkeypatch)
    monkeypatch.setattr(stand_in_command, "ask_model", hub_goes)
    spawned = SpawnedReports()

    assert _decided_nothing(stop(asked(tmp_path), spawner=spawned))
    assert spawned.said() == [("waiting", HANDOFF)]
    assert _hub_case(hub)[0] == CaseState.JUDGING


def test_a_hub_that_is_away_at_the_declining_leaves_the_case_settled(
    hub: InProcessHub, stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    stub_model(monkeypatch, SETTLES)
    assert reason_in(stop(asked(tmp_path))[1]) == own_reason("Run it.", 1)
    hub.stop()

    assert _decided_nothing(stop(sent_back(tmp_path, TEXT, case=1)))
    assert _hub_case(hub) == (CaseState.SETTLED, None)


def test_a_lost_reply_leaves_it_settled_and_asking_again_is_a_second_case(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    stub_model(monkeypatch, SETTLES)
    run = LocalSteps.run

    def loses_the_settling(self: LocalSteps, step: Any, request: Any) -> Any:
        reply = run(self, step, request)
        if step is CASE_SETTLE:
            raise HubUnreachableError("no reply")
        return reply

    spawned = SpawnedReports()
    with monkeypatch.context() as patched:
        patched.setattr(LocalSteps, "run", loses_the_settling)
        assert _decided_nothing(stop(asked(tmp_path), spawner=spawned))
    assert spawned.said() == [("waiting", HANDOFF)]
    assert [case.status.state for case in cases()] == [CaseState.SETTLED]

    _, out, _ = stop(asked(tmp_path))

    assert reason_in(out) == own_reason("Run it.", 2)
    assert len(cases()) == 2


@pytest.mark.parametrize(
    ("meanwhile", "reason"),
    [
        ("the time runs out", CaseReason.NO_REPLY),
        ("he turns decisions off", CaseReason.DECISIONS_STOPPED),
    ],
)
def test_a_decision_the_hub_does_not_keep_is_not_given(
    stop: Stop,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    meanwhile: str,
    reason: CaseReason,
) -> None:
    def changes(*_asked: object, **_limits: object) -> ModelReply:
        if reason is CaseReason.DECISIONS_STOPPED:
            configure(stand_in_decides=False)
        else:
            _lapse_the_judgement()
        return ModelReply(SETTLES, COST_USD, SECONDS)

    stub_check(monkeypatch)
    monkeypatch.setattr(stand_in_command, "ask_model", changes)
    spawned = SpawnedReports()

    assert stop(asked(tmp_path), spawner=spawned) == (0, "", ""), meanwhile
    assert spawned.said() == [("waiting", HANDOFF)]
    (case,) = cases()
    assert (case.status.reason, case.decision) == (reason, None)


def _lapse_the_judgement() -> None:
    with open_state_store(state_layout()) as store, store.write() as transaction:
        transaction.execute("UPDATE cases SET judge_by = opened_at")


def test_with_decisions_off_no_model_is_asked(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    configure(stand_in_decides=False)
    model = stub_model(monkeypatch, SETTLES)

    assert stop(asked(tmp_path)) == (0, "", "")
    assert model.prompts == []
    assert [case.status.reason for case in cases()] == [CaseReason.DECISIONS_STOPPED]


def test_when_cf_fails_the_case_says_the_member_is_unknown(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    model = stub_model(monkeypatch, SETTLES)

    assert stop(asked(tmp_path), cf_run=fake_cf_run(None)) == (0, "", "")
    assert model.prompts == []
    (case,) = cases()
    assert (case.status.reason, case.opening.member_id) == (
        CaseReason.MEMBER_UNKNOWN,
        None,
    )


def test_a_model_that_failed_leaves_the_case_to_him_and_says_why(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    stub_model(monkeypatch, StandInError("the model call timed out"))

    ended = stop(asked(tmp_path))

    assert ended == (1, "", "amoeba stand-in: the model call timed out\n")
    (case,) = cases()
    assert (case.status.reason, case.detail) == (
        CaseReason.MODEL_FAILED,
        "the model call timed out",
    )


def test_a_rules_file_that_is_not_utf_8_settles_the_case_as_failed(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    model = stub_model(monkeypatch, SETTLES)
    session = asked(tmp_path)
    rules = tmp_path / "CLAUDE.md"
    rules.write_bytes(b"caf\xe9")

    ended = stop(session)

    assert ended == (1, "", f"amoeba stand-in: {rules} is not UTF-8 text\n")
    assert model.prompts == []
    (case,) = cases()
    assert (case.status.reason, case.detail) == (
        CaseReason.MODEL_FAILED,
        f"{rules} is not UTF-8 text",
    )


def test_a_reply_that_is_not_utf_8_settles_the_case_as_failed(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    programs = tmp_path / "bin"
    programs.mkdir()
    claude = programs / "claude"
    claude.write_text("#!/bin/sh\ncat >/dev/null\nprintf '\\351'\n", encoding="utf-8")
    claude.chmod(0o755)
    monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")

    code, out, err = stop(asked(tmp_path))

    assert (code, out) == (1, "")
    assert err.startswith("amoeba stand-in: the model call failed: 'utf-8' codec")
    assert len(err.splitlines()) == 1
    assert [case.status.reason for case in cases()] == [CaseReason.MODEL_FAILED]


def test_a_transcript_entry_with_a_malformed_id_decides_nothing(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    model = stub_model(monkeypatch, SETTLES)
    session = session_input(tmp_path, pm_prompt("Implement it.", "zebra 7"), TEXT)

    ended = stop(session, HANDOFF)

    assert _decided_nothing(ended)
    assert "Implement it." not in ended[2]
    assert "zebra 7" not in ended[2]
    assert model.prompts == []
    assert cases() == []


@pytest.mark.parametrize("session_id", [None, "", 7, "two words"])
def test_a_session_with_no_usable_id_decides_nothing(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, session_id: object
) -> None:
    model = stub_model(monkeypatch, SETTLES)

    assert _decided_nothing(stop({**asked(tmp_path), "session_id": session_id}))
    assert model.prompts == []


# --- the times ------------------------------------------------------------------------


def test_the_longest_judgement_and_both_calls_fit_in_the_hooks_time() -> None:
    calls = 2 * TICK_BOUND_SECONDS
    assert MAX_JUDGE_TURN_SECONDS + calls + SPARE_SECONDS <= STAND_IN_TIMEOUT


@pytest.mark.parametrize(("cf_seconds", "expected"), [(1, [70]), (30, [55]), (110, [])])
def test_a_slow_cf_shortens_the_models_time(
    stop: Stop,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    cf_seconds: int,
    expected: list[float],
) -> None:
    configure(judge_turn_seconds=90)
    model = stub_model(monkeypatch, SETTLES)
    passed = [0]
    clock = SimpleNamespace(monotonic_ns=lambda: passed[0])
    monkeypatch.setattr(stand_in_command, "time", clock)

    def slow_cf(argv: Sequence[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        passed[0] += cf_seconds * 10**9
        return NO_PROJECT(argv, **kwargs)

    stop(asked(tmp_path), cf_run=slow_cf)

    # The check's 20 seconds are kept back, and with no more than those none is asked.
    assert model.limits == expected
