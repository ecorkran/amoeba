"""``amoeba stand-in``: the case each hand-off becomes (slice 320, D2, D5, D10)."""

from __future__ import annotations

import subprocess
from contextlib import AbstractContextManager, nullcontext
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from operations.case_steps_support import CaseRig
from store.message_support import PROGRAM, seed_members
from transcript_entries import (
    TEXT,
    TOOL_USE,
    dialog_answer,
    dialog_question,
    pm_prompt,
    stand_in_feedback,
)

from amoeba.cli import stand_in_case
from amoeba.config.home import logs_dir, state_layout
from amoeba.operations.local_store import open_state_store
from amoeba.operations.stand_in import (
    MESSAGE_MAX_CHARS,
    REQUEST_MAX_CHARS,
    Judgement,
    Verdict,
    reason_for,
)
from amoeba.operations.stand_in_said import DIALOGS_MAX_CHARS
from amoeba.operations.steps.model_base import Step
from amoeba.operations.steps.models_cases import (
    CASE_TEXT_MAX_CHARS,
    SEEN_ENTRIES_MAX,
)
from amoeba.operations.steps.models_mandates import MANDATE_LOOK, MandateLookReply
from amoeba.operations.turn_decisions import MAX_DECISIONS_PER_TURN
from amoeba.store.case_values import BasisKind, CaseReason, CaseState
from amoeba.store.vocabulary import StandingReach
from cli.stand_in_support import (
    ASKED,
    DECISION_COST_USD,
    DECISION_SECONDS,
    HANDOFF,
    SESSION,
    SETTLES,
    FakeModel,
    Stop,
    asked,
    basis_kinds,
    cases,
    give_standing_answer,
    own_reason,
    reason_in,
    sent_back,
    session_input,
    stub_model,
)

# --- what becomes a case -------------------------------------------------------------


def test_a_settled_hand_off_is_a_case_with_what_it_rests_on(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    session = asked(tmp_path)
    ruling = "When a review has valid findings, fix them and commit."
    number = give_standing_answer(ruling)
    model = stub_model(
        monkeypatch, Judgement(Verdict.SETTLED, "Fix F001.", standing=number)
    )

    code, out, _ = stop(session, f"Two findings.\n{HANDOFF}")

    (case,) = cases()
    given = f"{datetime.now(UTC):%Y-%m-%d}"
    assert f"- #{number} [all] given {given}: {ruling}" in model.prompts[0]
    assert code == 0
    assert reason_in(out).startswith(
        reason_for("Fix F001.", 1).partition("Fix F001.")[0] + "Fix F001."
    )
    assert f"standing answer #{number}, given {given}" in reason_in(out)
    assert f'"{ruling}"' in reason_in(out)
    assert "`amoeba list standing`" in reason_in(out)
    assert reason_in(out).endswith(f"`amoeba activity case:{case.case_id}` shows it.")
    assert (case.status.state, case.decision) == (CaseState.SETTLED, "Fix F001.")
    assert (case.opening.asked, case.opening.message) == (
        HANDOFF,
        f"Two findings.\n{HANDOFF}",
    )
    assert [(shown.entry_uuid, shown.text) for shown in case.opening.requests] == [
        ("p1", "Implement the slice.")
    ]
    [basis] = case.based_on
    assert (basis.kind, basis.number, basis.text) == (
        BasisKind.STANDING,
        number,
        ruling,
    )
    assert (case.model, case.cost_usd, case.seconds) == (
        model.models[0],
        DECISION_COST_USD,
        DECISION_SECONDS,
    )
    assert not (logs_dir() / "stand-in").exists()


def test_a_message_that_hands_nothing_over_makes_no_case(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    called, model = _only_looks(monkeypatch)

    assert stop(asked(tmp_path), "Done.", cf_run=_never_run) == (0, "", "")
    assert called == [MANDATE_LOOK.name]
    assert model.prompts == []


def test_a_session_he_asked_nothing_of_makes_no_case(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    called, _ = _only_looks(monkeypatch)

    assert stop(session_input(tmp_path, TEXT), cf_run=_never_run) == (0, "", "")
    assert called == [MANDATE_LOOK.name]


def _never_run(*_args: object, **_kw: object) -> subprocess.CompletedProcess[str]:
    raise AssertionError("cf is not asked")


def _only_looks(monkeypatch: pytest.MonkeyPatch) -> tuple[list[str], FakeModel]:
    """A hub that has no mandate for the session, and must not be asked for more: the
    names of the steps it was asked for, and the model."""
    called: list[str] = []

    class Looks:
        def run(self, step: Step[Any, Any], _request: object) -> MandateLookReply:
            called.append(step.name)
            assert step is MANDATE_LOOK
            return MandateLookReply(carried=None)

    def steps(*_args: object, **_kw: object) -> AbstractContextManager[Looks]:
        return nullcontext(Looks())

    monkeypatch.setattr(stand_in_case, "steps_for", steps)
    return called, stub_model(monkeypatch, SETTLES)


def test_long_texts_are_cut_and_say_so(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    long = "x" * 20_000
    stub_model(monkeypatch, Judgement(Verdict.SETTLED, long))
    session = session_input(tmp_path, pm_prompt(long, "p1"), TEXT)

    _, out, _ = stop(session, f"{HANDOFF} {long}")

    (case,) = cases()
    [shown] = case.opening.requests
    assert (len(case.opening.message), case.opening.message_cut) == (
        MESSAGE_MAX_CHARS,
        True,
    )
    assert (len(shown.text), shown.cut) == (REQUEST_MAX_CHARS, True)
    # What the agent is told is what is on record.
    assert reason_in(out) == own_reason("x" * CASE_TEXT_MAX_CHARS, 1)
    assert case.decision == "x" * CASE_TEXT_MAX_CHARS


def test_the_opening_names_what_the_transcript_held_already(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    now = datetime.now(UTC)
    old, recent = now - timedelta(hours=1), now - timedelta(seconds=20)
    question = dialog_question("Blue or green?", ("Green", "the colour"))
    stub_model(monkeypatch, SETTLES)
    session = session_input(
        tmp_path,
        pm_prompt("not shown and old", "p0", old),
        pm_prompt("one", "p1", old),
        pm_prompt("two", "p2", old),
        dialog_answer([question], {"Blue or green?": "Green"}, "d1", recent),
        pm_prompt("three", "p3", recent),
        TEXT,
    )

    stop(session)

    (case,) = cases()
    assert case.opening.seen_entries == ("p1", "p2", "d1", "p3")


def test_only_the_newest_entries_are_named(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    now = datetime.now(UTC)
    typed = [pm_prompt("go", f"p{i}", now) for i in range(SEEN_ENTRIES_MAX + 5)]
    stub_model(monkeypatch, SETTLES)

    stop(session_input(tmp_path, *typed, TEXT))

    (case,) = cases()
    assert case.opening.seen_entries == tuple(
        f"p{i}" for i in range(5, SEEN_ENTRIES_MAX + 5)
    )


# --- a number that was not shown ------------------------------------------------------


def test_a_standing_answer_that_was_not_shown_is_no_basis(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    session = asked(tmp_path)
    with open_state_store(state_layout()) as store, store.write() as transaction:
        seed_members(transaction)
    number = give_standing_answer("Never.", StandingReach.PROGRAM, PROGRAM)
    stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it.", standing=number))

    _, out, _ = stop(session)

    assert reason_in(out) == own_reason("Run it.", 1)
    assert basis_kinds() == [BasisKind.JUDGMENT]


def test_a_standing_number_that_matches_no_answer_adds_no_quote(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    session = asked(tmp_path)
    give_standing_answer("Prefer small files.")
    stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it.", standing=99))

    _, out, _ = stop(session)

    assert reason_in(out) == own_reason("Run it.", 1)
    assert basis_kinds() == [BasisKind.JUDGMENT]


def test_a_dialog_answer_past_the_prompts_bound_is_no_basis(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    session = asked(tmp_path)
    words = "y" * CASE_TEXT_MAX_CHARS
    with open_state_store(state_layout()) as store:
        rig = CaseRig(store)
        rig.now = datetime.now(UTC)
        numbers = [
            rig.say(f"d{i}", words, conversation=SESSION, question="Which?")
            for i in range(DIALOGS_MAX_CHARS // CASE_TEXT_MAX_CHARS + 1)
        ]
    model = stub_model(
        monkeypatch, Judgement(Verdict.SETTLED, "Run it.", said=numbers[0])
    )

    _, out, _ = stop(session)

    assert f"- said {numbers[-1]}\n" in model.prompts[0]
    assert f"- said {numbers[0]}\n" not in model.prompts[0]
    assert reason_in(out) == own_reason("Run it.", 1)
    assert basis_kinds() == [BasisKind.JUDGMENT]


# --- after a decision -----------------------------------------------------------------


def test_an_agent_that_acknowledges_with_no_tool_accepted_the_decision(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    stub_model(monkeypatch, SETTLES)
    stop(asked(tmp_path))

    ended = stop(sent_back(tmp_path, TEXT, case=1), "Understood, it is out already.")

    assert ended == (0, "", "")
    assert [case.status.state for case in cases()] == [CaseState.SETTLED]


def test_an_agent_that_asks_again_with_no_tool_declined_it(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    model = stub_model(monkeypatch, SETTLES)
    stop(asked(tmp_path))
    again = f"I did not run it. {HANDOFF}"

    ended = stop(sent_back(tmp_path, TEXT, case=1), again, cf_run=_never_run)

    (case,) = cases()
    assert ended == (0, "", "")
    assert (case.status.state, case.status.reason) == (
        CaseState.FOR_PM,
        CaseReason.DECLINED,
    )
    assert (case.decision, case.detail) == ("Run it.", again)
    assert len(model.prompts) == 1


def test_an_agent_that_worked_and_asks_something_else_opens_a_second_case(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    stub_model(monkeypatch, SETTLES)
    stop(asked(tmp_path))

    stop(sent_back(tmp_path, TOOL_USE, TEXT, case=1), "Reviewed. Which name?")

    first, second = cases()
    assert first.status.state is CaseState.SETTLED
    assert second.opening.asked == "Reviewed. Which name?"


def test_the_sixth_hand_off_of_a_turn_goes_to_him_unjudged(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    model = stub_model(monkeypatch, SETTLES)
    given = [
        entry
        for number in range(1, MAX_DECISIONS_PER_TURN + 1)
        for entry in (stand_in_feedback("Go on.", number), TOOL_USE, TEXT)
    ]
    session = session_input(tmp_path, ASKED, TEXT, *given)

    ended = stop({**session, "stop_hook_active": True})

    assert ended == (0, "", "")
    assert model.prompts == []
    assert [case.status.reason for case in cases()] == [CaseReason.TURN_LIMIT]


def test_a_turn_another_hook_sent_back_goes_to_him_unjudged(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    model = stub_model(monkeypatch, SETTLES)

    ended = stop({**asked(tmp_path), "stop_hook_active": True})

    assert ended == (0, "", "")
    assert model.prompts == []
    assert [case.status.reason for case in cases()] == [CaseReason.OTHER_HOOK]


def test_a_decision_of_the_release_before_cases_is_declined_with_no_case(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    called, _ = _only_looks(monkeypatch)
    session = session_input(tmp_path, ASKED, TEXT, stand_in_feedback("Run it."), TEXT)

    ended = stop({**session, "stop_hook_active": True}, cf_run=_never_run)

    assert ended == (0, "", "")
    assert called == [MANDATE_LOOK.name]
