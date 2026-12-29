"""Cases through a real hub, from two machines (slice 320): whose machine a case is of,
the hub's own model and switch, what ends a case, and a hub that is down, that removed
the machine, or that speaks another door version."""

from __future__ import annotations

import time
from collections.abc import Callable, Generator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Final

import pytest
from cf_fixtures import OUTSIDE_ANY_PROJECT, fake_cf_run
from cli.record_said_support import FakeClock
from cli.stand_in_support import (
    SETTLES,
    FakeModel,
    configure,
    run_stop,
    stub_check,
    stub_model,
)
from operations.case_steps_support import open_document
from operations.status_support import FakeCf
from store.decision_support import CORE, LINT
from store.seed import insert_checkout
from transcript_entries import TEXT, pm_prompt, write_transcript
from user_configs import user_config

from amoeba.cli import stand_in_command
from amoeba.cli.record_said_command import run_record_said
from amoeba.config.home import HOME_VARIABLE
from amoeba.hub.admin import rm_machine
from amoeba.operations.stand_in_decide import CHECK_SECONDS
from amoeba.operations.stand_in_reply import ModelReply
from amoeba.store.case_values import CaseClosedReason, CaseReason, CaseState
from amoeba.store.cases import Case, case_from_row
from amoeba.store.sql_cases import CASE_COLUMNS
from amoeba.wire.protocol import (
    HEADER_DOOR_VERSION,
    UPGRADE_COMMAND,
    RefusalCode,
    RefusedReply,
)
from amoeba.wire.times import DOOR_VERSION, TICK_BOUND_SECONDS
from amoeba.wiring_door import join
from hub.call_support import NOW, result_of
from hub.in_process_hub import InProcessHub
from hub.join_support import code_reader, joined_token

ALPHA: Final = "alpha"
BETA: Final = "beta"
MEMBER_OF: Final = {ALPHA: CORE, BETA: LINT}
HANDOFF: Final = "All done. Want me to merge it?"
#: The hub's, and not what a machine's own config says.
HUB_MODEL: Final = "the-hubs-model"
HUB_SECONDS: Final = 33.0
#: The door version of the release before look-ups.
BEFORE_LOOK_UPS: Final = 11
#: What the hook takes of its own beside the one call, on a busy test machine.
OWN_SECONDS: Final = 5.0


@dataclass
class Machines:
    """A serving hub and two machines joined to it, each with one session."""

    root: Path
    hub: InProcessHub
    monkeypatch: pytest.MonkeyPatch
    capsys: pytest.CaptureFixture[str]

    @contextmanager
    def on(self, name: str) -> Generator[Path]:
        """The checkout of machine ``name``, with the environment pointed at it."""
        with self.monkeypatch.context() as patch:
            patch.setenv(HOME_VARIABLE, str(self.root / name))
            yield self.root / name / "checkout"

    def join(self, name: str) -> None:
        with self.on(name) as checkout:
            checkout.mkdir(parents=True)
            configure(judge_model="this-machines-model", judge_turn_seconds=31)
            code = code_reader(self.hub, name)
            join(self.hub.address, name, code, set_aside_local=False)

    def add_checkout(self, name: str) -> None:
        """The checkout of the machine's member there; the rig seeds alpha's only."""
        with self.on(name) as checkout:
            acting = self.hub.rig.machine(joined_token())
        assert acting is not None
        member = MEMBER_OF[name]
        with self.hub.rig.open_store() as store:
            store.act_as(acting)
            with store.write() as transaction:
                insert_checkout(
                    transaction,
                    member_id=member,
                    cf_project_id=member,
                    path=str(checkout),
                    now=NOW,
                )

    def set_hub(self, **changed: object) -> None:
        self.hub.rig.config = lambda: user_config().model_copy(update=changed)

    def end_turn(self, name: str) -> tuple[int, str, str]:
        """The hook at the end of a turn of the machine's session."""
        with self.on(name) as checkout:
            transcript = write_transcript(
                checkout / "session.jsonl", pm_prompt("Do it.", "entry-1"), TEXT
            )
            return run_stop(
                self.monkeypatch,
                self.capsys,
                {
                    "session_id": session_of(name),
                    "cwd": str(checkout),
                    "transcript_path": str(transcript),
                    "last_assistant_message": HANDOFF,
                },
                cf_run=FakeCf({checkout: MEMBER_OF[name]}),
            )

    def he_writes(self, name: str, words: str) -> None:
        """His next message in the machine's session, recorded by its own hook."""
        clock = FakeClock(now=datetime.now(UTC) + timedelta(minutes=1))
        with self.on(name) as checkout:
            transcript = write_transcript(
                checkout / "session.jsonl", pm_prompt(words, "entry-2", clock.now)
            )
            code = run_record_said(
                session_of(name),
                str(transcript),
                str(checkout),
                cf_run=fake_cf_run(OUTSIDE_ANY_PROJECT),
                waiting=clock.waiting(),
            )
        assert code == 0

    def cases(self, now: datetime | None = None) -> list[Case]:
        """Every case on the hub as a read at ``now`` gives it, oldest first."""
        rows = self.hub.rig.rows(
            f"SELECT {CASE_COLUMNS} FROM cases ORDER BY case_id"  # noqa: S608
        )
        return [case_from_row(row, now or datetime.now(UTC)) for row in rows]


def session_of(machine: str) -> str:
    return f"session-on-{machine}"


@pytest.fixture
def machines(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> Iterator[Machines]:
    with InProcessHub(tmp_path / "hub") as hub:
        hub.rig.follows = lambda: datetime.now(UTC)
        both = Machines(tmp_path, hub, monkeypatch, capsys)
        both.set_hub(judge_model=HUB_MODEL, judge_turn_seconds=int(HUB_SECONDS))
        both.join(ALPHA)
        both.join(BETA)
        both.add_checkout(BETA)
        yield both


@pytest.fixture
def model(monkeypatch: pytest.MonkeyPatch) -> FakeModel:
    return stub_model(monkeypatch, SETTLES)


def test_a_case_is_of_the_machine_it_was_made_on_and_judged_as_the_hub_says(
    machines: Machines, model: FakeModel
) -> None:
    ended = [machines.end_turn(name) for name in (ALPHA, BETA)]

    assert [(code, err) for code, _, err in ended] == [(0, ""), (0, "")]
    assert all('"block"' in out for _, out, _ in ended)
    cases = machines.cases()
    assert [
        (case.machine, case.opening.member_id, case.opening.conversation_id)
        for case in cases
    ] == [(name, MEMBER_OF[name], session_of(name)) for name in (ALPHA, BETA)]
    assert [case.status.state for case in cases] == [CaseState.SETTLED] * 2
    assert [case.decision_no for case in cases] == [1, 2]
    assert [case.model for case in cases] == [HUB_MODEL] * 2
    assert model.models == [HUB_MODEL] * 2
    # Less the check's part and the reading of the rules.
    left = HUB_SECONDS - CHECK_SECONDS
    assert all(left - OWN_SECONDS < limit <= left for limit in model.limits)


def test_with_the_hubs_switch_off_neither_machine_is_sent_back(
    machines: Machines, model: FakeModel
) -> None:
    machines.set_hub(stand_in_decides=False)

    assert [machines.end_turn(name) for name in (ALPHA, BETA)] == [(0, "", "")] * 2

    assert model.prompts == []
    assert [
        (case.machine, case.status.state, case.status.reason)
        for case in machines.cases()
    ] == [
        (name, CaseState.FOR_PM, CaseReason.DECISIONS_STOPPED) for name in (ALPHA, BETA)
    ]


def test_with_the_hub_down_a_case_is_not_decided_within_the_bound(
    machines: Machines, model: FakeModel
) -> None:
    machines.hub.stop()
    started = time.monotonic()

    code, out, err = machines.end_turn(ALPHA)

    assert time.monotonic() - started < TICK_BOUND_SECONDS + OWN_SECONDS
    assert (code, out) == (1, "")
    assert err.startswith("amoeba stand-in: decided nothing: ")
    assert machines.hub.address in err
    assert len(err.splitlines()) == 1
    assert model.prompts == []


def test_his_next_message_closes_the_case_of_that_conversation_only(
    machines: Machines,
) -> None:
    machines.set_hub(stand_in_decides=False)
    machines.end_turn(ALPHA)
    machines.end_turn(BETA)

    machines.he_writes(ALPHA, "Yes, merge it.")

    on_alpha, on_beta = machines.cases()
    assert (on_alpha.status.state, on_alpha.status.closed_reason) == (
        CaseState.CLOSED,
        CaseClosedReason.HE_WROTE,
    )
    assert on_beta.status.state is CaseState.FOR_PM


def test_a_machine_removed_during_a_judgement_leaves_a_case_that_ends_by_age(
    machines: Machines, monkeypatch: pytest.MonkeyPatch
) -> None:
    def removes_beta(*_asked: object, **_limits: object) -> ModelReply:
        rm_machine(machines.hub.rig.layout, BETA, datetime.now(UTC))
        return ModelReply(SETTLES, 0.02, 7.5)

    stub_check(monkeypatch)
    monkeypatch.setattr(stand_in_command, "ask_model", removes_beta)

    code, out, err = machines.end_turn(BETA)

    assert (code, out) == (1, "")
    assert "decided nothing: " in err
    (judging,) = machines.cases()
    assert judging.status.state is CaseState.JUDGING
    assert judging.judge_by is not None
    (lapsed,) = machines.cases(judging.judge_by)
    assert (lapsed.machine, lapsed.status.state, lapsed.status.reason) == (
        BETA,
        CaseState.FOR_PM,
        CaseReason.NO_REPLY,
    )
    # After its days are over, any machine's call records how it ended.
    stub_model(monkeypatch, SETTLES)
    machines.hub.rig.follows = _days_later(user_config().case_open_days + 1)
    machines.end_turn(ALPHA)
    assert machines.hub.rig.rows(
        "SELECT state, reason, closed_reason FROM cases WHERE machine = 'beta'"
    ) == [
        (CaseState.CLOSED, CaseReason.NO_REPLY, CaseClosedReason.AGED),
    ]


def _days_later(days: int) -> Callable[[], datetime]:
    return lambda: datetime.now(UTC) + timedelta(days=days)


def test_a_machine_from_before_look_ups_is_refused_and_told_to_upgrade(
    machines: Machines, model: FakeModel
) -> None:
    with machines.on(ALPHA):
        token = joined_token()
    older = machines.hub.rig.call(
        "case_open",
        open_document(),
        token=token,
        headers={HEADER_DOOR_VERSION: str(BEFORE_LOOK_UPS)},
    )
    refused = result_of(older)
    assert isinstance(refused, RefusedReply)
    assert refused.code is RefusalCode.DOOR_VERSION
    assert str(BEFORE_LOOK_UPS) in refused.message

    machines.hub.stop()
    machines.hub.door_version = DOOR_VERSION + 1
    machines.hub.start()
    code, out, err = machines.end_turn(ALPHA)

    assert (code, out) == (1, "")
    assert "decided nothing: " in err
    assert UPGRADE_COMMAND in err
    assert model.prompts == []
    assert machines.cases() == []
