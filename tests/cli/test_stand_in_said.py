"""``amoeba stand-in`` with the session's record of the user's words (slice 271, D7):
the records are written by ``record-said``'s own child and read as the hook reads
them."""

from __future__ import annotations

import io
import json
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from cf_fixtures import OUTSIDE_ANY_PROJECT, fake_cf_run
from hub_fixture import FIRST, two_machine_hub
from ps_fakes import fake_ps
from transcript_entries import (
    TEXT,
    dialog_answer,
    dialog_question,
    pm_prompt,
    write_transcript,
)

from amoeba.cli import stand_in_command
from amoeba.cli.claude_hooks import STAND_IN_TIMEOUT
from amoeba.cli.day_log import recent_lines
from amoeba.cli.record_said_command import run_record_said
from amoeba.operations.client_process import PS_TIMEOUT_SECONDS
from amoeba.operations.said_models import SAID_LIST_LIMIT
from amoeba.operations.stand_in import Judgement, Verdict
from amoeba.operations.stand_in_reply import ModelReply
from amoeba.wire.times import TICK_BOUND_SECONDS
from cli.record_said_support import MARKER, SESSION, FakeClock, records, write_config
from cli.report_turn_support import SpawnedReports

CHOICE = "Merge now or hold?"


@pytest.fixture
def clock() -> FakeClock:
    write_config()
    return FakeClock()


def _no_standing(_cwd: Path) -> str:
    return ""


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
    prompts: list[str] = []

    def model(prompt: str, model: str, seconds: float) -> ModelReply:
        prompts.append(prompt)
        judgement = Judgement(Verdict.SETTLED, "Go on.", standing=standing, said=said)
        return ModelReply(judgement, None, None)

    monkeypatch.setattr(stand_in_command, "ask_model", model)
    hook_input = {
        "session_id": SESSION,
        "cwd": str(tmp_path),
        "transcript_path": str(transcript),
        "last_assistant_message": "Want me to?",
    }
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(hook_input)))
    code = stand_in_command.run_stand_in(spawner=SpawnedReports(), ps_runner=fake_ps())
    assert code == 0
    reason = json.loads(capsys.readouterr().out)["reason"]
    (prompt,) = prompts
    return reason, prompt


def _judgement_lines() -> list[dict[str, Any]]:
    since = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    return recent_lines(stand_in_command.LOG_DIR_NAME, since)


@pytest.fixture(autouse=True)
def _quiet_standing(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setattr(stand_in_command, "gather_standing", _no_standing)
    yield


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
    assert [line["said"] for line in _judgement_lines()] == [number]


def test_a_verdict_naming_a_dialog_answer_quotes_it_and_the_log_has_the_number_only(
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
    (line,) = _judgement_lines()
    assert line["said"] == number
    assert MARKER not in json.dumps(line)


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
    assert [line["said"] for line in _judgement_lines()] == [None]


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
    answer = stand_in_command.StandingAnswer(
        number=7, reach="all", given="2026-12-01", text="Merge when green."
    )

    def one_standing(_cwd: Path) -> tuple[stand_in_command.StandingAnswer, ...]:
        return (answer,)

    monkeypatch.setattr(stand_in_command, "gather_standing", one_standing)
    transcript = _transcript(tmp_path, pm_prompt("Merge it.", "p1", clock.now))
    _record_said(tmp_path, transcript, clock)

    reason, _ = _stop(
        monkeypatch, capsys, tmp_path, transcript, _number("p1"), standing=7
    )

    assert reason.index("standing answer #7") < reason.index("the user's words")


def test_records_that_cannot_be_read_are_a_line_and_the_judgement_is_made(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    with two_machine_hub(tmp_path) as hub:
        monkeypatch.setenv("AMOEBA_HOME", str(hub.clients[FIRST].home))
        hub.stop()
        transcript = _transcript(tmp_path, pm_prompt("Merge it.", "p1"))

        reason, prompt = _stop(monkeypatch, capsys, tmp_path, transcript, 1)

    assert "(the record of the user's words could not be read: " in prompt
    assert "[1 of 1]\nMerge it." in prompt
    assert "Go on." in reason
    assert "This rests on" not in reason


def test_the_judge_both_reads_and_ps_fit_inside_the_hooks_own_timeout() -> None:
    reads = 2 * TICK_BOUND_SECONDS  # the standing answers and the records

    judging = stand_in_command.JUDGE_TIMEOUT_SECONDS + reads
    assert judging + PS_TIMEOUT_SECONDS < STAND_IN_TIMEOUT
