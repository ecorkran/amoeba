"""``amoeba stand-in`` when what is asked about is already done (slice 322, D7)."""

from __future__ import annotations

from pathlib import Path

import pytest
from store.case_support import look_up
from transcript_entries import TEXT

from amoeba.operations.already_done import Done
from amoeba.operations.stand_in import (
    Judgement,
    Verdict,
    reason_for,
)
from amoeba.operations.stand_in_quotes import look_up_quote
from amoeba.store.case_values import BasisKind, CaseReason, CaseState
from cli.report_turn_support import SpawnedReports
from cli.stand_in_support import (
    Stop,
    asked,
    cases,
    reason_in,
    sent_back,
    stub_model,
)

RELEASED = "Version 0.9.0 is released: its tag is there. Nothing of it is left to do."
CLAIMED = Judgement(
    Verdict.ALREADY_DONE, f"{RELEASED}\nGo on.", look_ups=(1,), done=Done.RELEASE
)


def test_the_agent_is_told_that_it_is_done_and_where_that_shows(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    stub_model(monkeypatch, CLAIMED, look_up())
    spawned = SpawnedReports()

    code, out, err = stop(asked(tmp_path), "Release 0.9.0?", spawner=spawned)

    assert (code, err) == (0, "")
    decision = f"{CLAIMED.text}{look_up_quote(look_up())}"
    assert reason_in(out) == reason_for(decision, 1)
    assert look_up().fact in decision
    (case,) = cases()
    assert (case.status.state, case.decision) == (CaseState.SETTLED, CLAIMED.text)
    assert [(basis.kind, basis.number) for basis in case.based_on] == [
        (BasisKind.LOOK_UP, 1)
    ]
    assert spawned.said() == [("working", RELEASED)]


def test_an_agent_that_has_only_understood_leaves_it_settled(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    stub_model(monkeypatch, CLAIMED, look_up())
    stop(asked(tmp_path), "Release 0.9.0?")

    ended = stop(sent_back(tmp_path, TEXT, case=1), "Understood.")

    assert ended == (0, "", "")
    assert [case.status.state for case in cases()] == [CaseState.SETTLED]


def test_what_no_look_up_shows_ends_the_turn(
    stop: Stop, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    question = "Release 0.9.0?"
    stub_model(monkeypatch, CLAIMED, look_up(known=False))
    spawned = SpawnedReports()

    assert stop(asked(tmp_path), question, spawner=spawned) == (0, "", "")

    (case,) = cases()
    assert (case.status.state, case.status.reason) == (
        CaseState.FOR_PM,
        CaseReason.LEFT_TO_PM,
    )
    assert case.decision == f"Not shown by a look-up: {CLAIMED.text}"
    assert spawned.said() == [("waiting", question)]
