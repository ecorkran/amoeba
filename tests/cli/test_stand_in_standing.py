"""The stand-in's read of the standing answers goes through ``wiring.invoke`` as
``amoeba list standing`` does (slice 264, D7): a machine that is not joined reads its
own store, a joined one the hub's, and a hub that is down costs one try."""

from __future__ import annotations

import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from hub.adopt_support import run_cli
from hub.call_support import NOW
from hub.in_process_hub import InProcessHub
from hub.join_support import join_words, joined_token
from store_open import open_local_store
from transcript_entries import TEXT, pm_prompt, transcript_lines

from amoeba.cli import stand_in_command
from amoeba.cli.stand_in_command import gather_standing
from amoeba.client.errors import HubUnreachableError
from amoeba.config.home import config_path, state_layout
from amoeba.config.starter import starter_text
from amoeba.operations.list_registry import StandingRow, StandingView
from amoeba.operations.list_view import DefaultListView
from amoeba.operations.stand_in import Judgement, StandingAnswer, Verdict
from amoeba.operations.stand_in_reply import ModelReply
from amoeba.operations.status_models import HereEntry, HereKind, StatusOutcome
from amoeba.store.machines import hash_token, machine_for_token
from amoeba.store.standing import give_standing, withdraw_standing
from amoeba.store.vocabulary import StandingReach
from amoeba.wire.times import TICK_BOUND_SECONDS

COULD_NOT_READ = "(the standing answers could not be read:"


@pytest.fixture(autouse=True)
def config() -> None:
    """The ``config.yaml`` that ``amoeba init`` writes: ``list`` loads it."""
    config_path().parent.mkdir(parents=True, exist_ok=True)
    config_path().write_text(starter_text(), encoding="utf-8")


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path / "hub", seeded=False) as running:
        yield running


def _give_locally(*rulings: str, withdraw: str | None = None) -> None:
    layout = state_layout()
    layout.state_home.mkdir(parents=True, exist_ok=True)
    with open_local_store(layout.store_path) as store, store.write() as transaction:
        for ruling in rulings:
            standing_id, _new = give_standing(
                transaction, ruling, StandingReach.ALL, None, None, NOW
            )
            if ruling == withdraw:
                withdraw_standing(transaction, standing_id, "changed my mind", NOW)


def _answer(text: str, number: int = 1) -> StandingAnswer:
    return StandingAnswer(
        number=number, reach="all", given=f"{NOW:%Y-%m-%d}", text=text
    )


def _give_on_the_hub(hub: InProcessHub, ruling: str) -> None:
    with hub.rig.open_store() as store:
        with store.read() as transaction:
            machine = machine_for_token(transaction, hash_token(joined_token()))
        assert machine is not None
        store.act_as(machine)
        with store.write() as transaction:
            give_standing(transaction, ruling, StandingReach.ALL, None, None, NOW)


def test_a_machine_that_is_not_joined_reads_its_own_active_answers(
    tmp_path: Path,
) -> None:
    _give_locally("Prefer small files.", "Old ruling.", withdraw="Old ruling.")

    answers = gather_standing(tmp_path)

    assert answers == (_answer("Prefer small files."),)


def test_a_joined_machine_reads_the_hubs_answers(
    tmp_path: Path, hub: InProcessHub, capsys: pytest.CaptureFixture[str]
) -> None:
    joined, out, _err = run_cli(capsys, "join", *join_words(hub), "-j")
    assert joined == 0, out
    _give_on_the_hub(hub, "A ruling the hub has.")

    answers = gather_standing(tmp_path)

    assert answers == (_answer("A ruling the hub has."),)


def _row(number: int, reach: StandingReach, where: str | None = None) -> StandingRow:
    member = where if reach is StandingReach.MEMBER else None
    return StandingRow(
        standing_id=number,
        reach=reach,
        program=where if reach is StandingReach.PROGRAM else None,
        member=None if member is None else f"project_{member}",
        member_name=member,
        given_at=NOW,
        text="After a reviewed merge, push main.",
        withdrawn_at=None,
        withdraw_reason=None,
    )


EVERYWHERE = _row(1, StandingReach.ALL)
SCOPED = (
    EVERYWHERE,
    _row(2, StandingReach.PROGRAM, "trading"),
    _row(3, StandingReach.MEMBER, "alpha"),
)
ALPHA = HereEntry(kind=HereKind.MEMBER, member="alpha", programs=("squadron",))
BETA = HereEntry(kind=HereKind.MEMBER, member="beta", programs=("trading",))


def _answered_from(
    monkeypatch: pytest.MonkeyPatch,
    rows: tuple[StandingRow, ...],
    here: HereEntry | Exception,
) -> list[object]:
    """``list standing`` gives ``rows`` and plain ``list`` gives ``here``; the
    documents asked for."""
    asked: list[object] = []

    def fake_invoke(
        _name: object, document: object, *_args: object, **_kw: object
    ) -> object:
        asked.append(document)
        if document:
            return StandingView(standing=rows)
        if isinstance(here, Exception):
            raise here
        return DefaultListView(
            outcome=StatusOutcome.LISTED, here=here, programs=(), members=()
        )

    monkeypatch.setattr(stand_in_command, "invoke", fake_invoke)
    return asked


def _numbers(found: tuple[StandingAnswer, ...] | str) -> list[int]:
    assert not isinstance(found, str), found
    return [answer.number for answer in found]


@pytest.mark.parametrize(
    ("here", "numbers"),
    [
        pytest.param(ALPHA, [1, 3], id="its-member"),
        pytest.param(BETA, [1, 2], id="its-program"),
        pytest.param(HereEntry(kind=HereKind.NOT_IN_PROGRAM), [1], id="no-member"),
    ],
)
def test_an_answer_is_used_only_where_it_reaches(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    here: HereEntry,
    numbers: list[int],
) -> None:
    _answered_from(monkeypatch, SCOPED, here)

    assert _numbers(gather_standing(tmp_path)) == numbers


def test_no_answer_is_used_when_a_narrower_one_cannot_be_placed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _answered_from(monkeypatch, SCOPED, HubUnreachableError("no reply"))

    line = gather_standing(tmp_path)

    assert isinstance(line, str)
    assert line.startswith(COULD_NOT_READ)


def test_answers_that_reach_everything_need_no_second_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    asked = _answered_from(
        monkeypatch, (EVERYWHERE,), HubUnreachableError("never asked")
    )

    assert _numbers(gather_standing(tmp_path)) == [1]
    assert len(asked) == 1


def test_a_decision_resting_on_a_standing_answer_quotes_it_in_full(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ruling = "When a review has valid findings, fix them and commit."
    _give_locally(ruling)
    prompts: list[str] = []

    def fake_model(prompt: str, _model: str, _seconds: float) -> ModelReply:
        prompts.append(prompt)
        return _reply(Judgement(Verdict.SETTLED, "Fix F001 and commit.", standing=1))

    monkeypatch.setattr(stand_in_command, "ask_model", fake_model)

    judgement = stand_in_command.judge(_hook_input(tmp_path))

    assert f"- #1 [all] given {NOW:%Y-%m-%d}: {ruling}" in prompts[0]
    assert judgement is not None
    assert judgement.decision.startswith("Fix F001 and commit.")
    assert f"standing answer #1, given {NOW:%Y-%m-%d}" in judgement.decision
    assert f'"{ruling}"' in judgement.decision
    assert "`amoeba list standing`" in judgement.decision


def test_a_standing_number_that_matches_no_answer_adds_no_quote(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _give_locally("Prefer small files.")

    def fake_model(_prompt: str, _model: str, _seconds: float) -> ModelReply:
        return _reply(Judgement(Verdict.SETTLED, "Run it.", standing=99))

    monkeypatch.setattr(stand_in_command, "ask_model", fake_model)

    judgement = stand_in_command.judge(_hook_input(tmp_path))

    assert judgement is not None
    assert judgement.decision == "Run it."


def _reply(judgement: Judgement) -> ModelReply:
    return ModelReply(judgement, None, None)


def _hook_input(tmp_path: Path) -> dict[str, Any]:
    transcript = tmp_path / "session.jsonl"
    transcript.write_text(
        "\n".join(transcript_lines(pm_prompt("Implement the slice.", "p1"), TEXT)),
        encoding="utf-8",
    )
    return {
        "session_id": "3f2a9c1e-0000-4000-8000-000000000002",
        "cwd": str(tmp_path),
        "transcript_path": str(transcript),
        "last_assistant_message": "Want me to run the task review too?",
    }


def test_with_the_hub_stopped_the_line_says_so_quickly_and_the_hook_goes_on(
    tmp_path: Path,
    hub: InProcessHub,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    joined, out, _err = run_cli(capsys, "join", *join_words(hub), "-j")
    assert joined == 0, out
    hub.stop()
    prompts: list[str] = []

    def fake_model(prompt: str, _model: str, _seconds: float) -> ModelReply:
        prompts.append(prompt)
        return _reply(Judgement(Verdict.FOR_PM, "Nothing standing could be read."))

    monkeypatch.setattr(stand_in_command, "ask_model", fake_model)

    started = time.monotonic()
    line = gather_standing(tmp_path)
    elapsed = time.monotonic() - started
    judgement = stand_in_command.judge(_hook_input(tmp_path))

    assert isinstance(line, str)
    assert line.startswith(COULD_NOT_READ), line
    assert elapsed < TICK_BOUND_SECONDS + 1
    assert judgement is not None
    assert COULD_NOT_READ in prompts[0]


def test_a_result_of_another_kind_is_the_could_not_read_line_not_a_raise(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def other_result(*_args: object, **_kwargs: object) -> object:
        return object()

    monkeypatch.setattr(stand_in_command, "invoke", other_result)

    line = gather_standing(tmp_path)

    assert isinstance(line, str)
    assert line.startswith(COULD_NOT_READ), line
    assert "list standing gave a object" in line
