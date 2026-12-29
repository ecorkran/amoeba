"""``amoeba stand-in`` with the session's record of the user's words (slice 271, D7):
the records are written by ``record-said``'s own child, and the hook gets them with the
case's terms (slice 320, D2)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from cf_fixtures import OUTSIDE_ANY_PROJECT, fake_cf_run
from hub_fixture import FIRST, two_machine_hub
from transcript_entries import (
    TEXT,
    dialog_answer,
    dialog_question,
    pm_prompt,
    write_transcript,
)

from amoeba.cli.record_said_command import run_record_said
from amoeba.operations.said_models import SAID_LIST_LIMIT
from amoeba.operations.stand_in import Judgement, Verdict
from amoeba.store.case_values import BasisKind
from cli.record_said_support import MARKER, SESSION, FakeClock, records, write_config
from cli.report_turn_support import files_holding
from cli.stand_in_support import (
    asked,
    cases,
    give_standing_answer,
    run_stop,
    stub_model,
)

CHOICE = "Merge now or hold?"


@pytest.fixture
def clock() -> FakeClock:
    write_config()
    return FakeClock()


def _dialog(clock: FakeClock, uuid: str, words: str) -> dict[str, Any]:
    question = dialog_question(CHOICE, (words, "one of the choices"))
    return dialog_answer([question], {CHOICE: words}, uuid, clock.now)


def _transcript(tmp_path: Path, *entries: dict[str, Any]) -> Path:
    return write_transcript(tmp_path / "session.jsonl", *entries)


def _record_said(tmp_path: Path, transcript: Path, clock: FakeClock) -> None:
    code = run_record_said(
        SESSION,
        str(transcript),
        str(tmp_path),
        cf_run=fake_cf_run(OUTSIDE_ANY_PROJECT),
        waiting=clock.waiting(),
    )
    assert code == 0


def _number(entry_uuid: str) -> int:
    (found,) = [record.id for record in records() if record.entry_uuid == entry_uuid]
    return found


def _stop(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
    transcript: Path,
    said: int | None,
    *,
    standing: int | None = None,
) -> tuple[str, str]:
    """Run the hook with a model that settles and names ``said``; the reason it
    printed, and the prompt the model was given."""
    judgement = Judgement(Verdict.SETTLED, "Go on.", standing=standing, said=said)
    model = stub_model(monkeypatch, judgement)
    hook_input = {
        "session_id": SESSION,
        "cwd": str(tmp_path),
        "transcript_path": str(transcript),
        "last_assistant_message": "Want me to?",
    }
    code, out, _ = run_stop(monkeypatch, capsys, hook_input)
    assert code == 0
    (prompt,) = model.prompts
    return json.loads(out)["reason"], prompt


def _rests_on() -> list[tuple[BasisKind, int | None]]:
    """What the one case the hook left rests on."""
    (case,) = cases()
    return [(basis.kind, basis.number) for basis in case.based_on]


def test_a_verdict_naming_a_shown_message_quotes_the_record(
    clock: FakeClock,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    transcript = _transcript(tmp_path, pm_prompt("Merge it.", "p1", clock.now), TEXT)
    _record_said(tmp_path, transcript, clock)
    number = _number("p1")

    reason, prompt = _stop(monkeypatch, capsys, tmp_path, transcript, number)

    assert f"[1 of 1] (said {number})\nMerge it." in prompt
    record = records()[0]
    assert f"record {number}, given {record.written_at:%Y-%m-%d %H:%M} UTC" in reason
    assert f"in `{tmp_path}` on `{record.machine}`" in reason
    assert 'quoted in full: "Merge it."' in reason
    assert _rests_on() == [(BasisKind.SAID, number)]


def test_a_verdict_naming_a_dialog_answer_quotes_it_and_no_log_holds_it(
    clock: FakeClock,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    transcript = _transcript(
        tmp_path,
        pm_prompt("Implement it.", "p1", clock.now),
        TEXT,
        _dialog(clock, "d1", MARKER),
    )
    _record_said(tmp_path, transcript, clock)
    number = _number("d1")

    reason, prompt = _stop(
        monkeypatch, capsys, tmp_path, transcript, number, standing=None
    )

    assert f"- said {number}\n" in prompt
    assert MARKER in reason
    assert f"check it with `amoeba said {number}`" in reason
    assert _rests_on() == [(BasisKind.SAID, number)]
    assert files_holding(MARKER) == []


def test_an_older_typed_message_is_no_dialog_answer(
    clock: FakeClock,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    typed = [pm_prompt(f"message {i}", f"p{i}", clock.now) for i in range(4)]
    transcript = _transcript(tmp_path, *typed)
    _record_said(tmp_path, transcript, clock)
    oldest = _number("p0")

    reason, prompt = _stop(monkeypatch, capsys, tmp_path, transcript, oldest)

    assert f"said {oldest}" not in prompt
    assert "This rests on" not in reason
    assert _rests_on() == [(BasisKind.JUDGMENT, None)]


def test_a_dialog_answer_past_the_newest_records_is_not_listed_or_quoted(
    clock: FakeClock,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    later = [
        pm_prompt(f"message {i}", f"p{i}", clock.now) for i in range(SAID_LIST_LIMIT)
    ]
    transcript = _transcript(tmp_path, _dialog(clock, "d1", "old choice"), *later)
    _record_said(tmp_path, transcript, clock)
    number = _number("d1")

    reason, prompt = _stop(monkeypatch, capsys, tmp_path, transcript, number)

    assert "old choice" not in prompt
    assert "This rests on" not in reason


@pytest.mark.parametrize("shown", [True, False])
def test_a_number_that_was_not_shown_leaves_the_verdict_standing(
    clock: FakeClock,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    shown: bool,
) -> None:
    transcript = _transcript(tmp_path, pm_prompt("Merge it.", "p1", clock.now))
    _record_said(tmp_path, transcript, clock)
    number = _number("p1") if shown else 999

    reason, _ = _stop(monkeypatch, capsys, tmp_path, transcript, number)

    assert "Go on." in reason
    assert ("This rests on the user's words" in reason) is shown


def test_both_quotes_can_be_in_one_verdict(
    clock: FakeClock,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    standing = give_standing_answer("Merge when green.")
    transcript = _transcript(tmp_path, pm_prompt("Merge it.", "p1", clock.now))
    _record_said(tmp_path, transcript, clock)

    reason, _ = _stop(
        monkeypatch, capsys, tmp_path, transcript, _number("p1"), standing=standing
    )

    assert reason.index(f"standing answer #{standing}") < reason.index(
        "the user's words"
    )


def test_records_that_cannot_be_read_decide_nothing_and_ask_no_model(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    model = stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Go on.", said=1))
    with two_machine_hub(tmp_path) as hub:
        monkeypatch.setenv("AMOEBA_HOME", str(hub.clients[FIRST].home))
        hub.stop()

        code, out, err = run_stop(
            monkeypatch,
            capsys,
            {**asked(tmp_path), "last_assistant_message": "Want me to?"},
        )

    assert (code, out) == (1, "")
    assert err.startswith("amoeba stand-in: decided nothing: HubUnreachableError: ")
    assert model.prompts == []
