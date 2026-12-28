"""Judging one hand-off (slice 321, D7): what the hook and the replay both get."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from claude_stub import Rule, install_claude, printed
from transcript_entries import (
    TEXT,
    newest_first,
    pm_prompt,
    stand_in_feedback,
)

from amoeba.operations.judge_input import JudgeInput, judge_input
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.stand_in import (
    Judgement,
    StandInError,
    StandingAnswer,
    Verdict,
    standing_quote,
)
from amoeba.operations.stand_in_judge import ask_model, judge_hand_off, prompt_of
from amoeba.operations.stand_in_reply import ModelReply
from amoeba.operations.stand_in_said import said_quote
from amoeba.operations.steps.models_cases import CASE_TEXT_MAX_CHARS
from amoeba.store.vocabulary import SaidSource

WRITTEN = datetime(2026, 12, 14, 13, 55, tzinfo=UTC)
ANSWER = StandingAnswer(7, "all", "2026-12-01", "Commit without asking.")


def _record(number: int, entry: str, text: str) -> SaidRecordView:
    return SaidRecordView(
        id=number,
        source=SaidSource.SESSION,
        session_id="s1",
        entry_uuid=entry,
        machine="alpha",
        project_id="p",
        directory="/repo",
        text=text,
        text_cut=False,
        question=None,
        question_cut=False,
        written_at=WRITTEN,
        expires_at=WRITTEN + timedelta(days=30),
    )


MESSAGE_RECORD = _record(412, "u2", "do the slice")
DIALOG_RECORD = _record(411, "d1", "the first one")


def _known() -> JudgeInput:
    lines = newest_first(
        pm_prompt("hello", "u1"),
        TEXT,
        pm_prompt("do the slice", "u2"),
        stand_in_feedback("Run the tests first.", 30),
    )
    return judge_input(
        lines,
        "Shall I commit? \ud83d",  # half a character, as a cut transcript has it
        "/repo",
        standing=[ANSWER],
        said=[MESSAGE_RECORD, DIALOG_RECORD],
        rules="# Rules\nBe brief.",
        memory="# Memory\nNothing.",
    )


class _Asked:
    """Answers with one judgement and keeps what it was asked."""

    def __init__(self, judgement: Judgement) -> None:
        self._judgement = judgement
        self.asked: list[tuple[str, str, float]] = []

    def __call__(self, prompt: str, model: str, seconds: float) -> ModelReply:
        self.asked.append((prompt, model, seconds))
        return ModelReply(self._judgement, 0.02, 1.5)


def test_the_input_holds_what_the_transcript_and_the_records_say() -> None:
    known = _known()

    assert known.requests == ("hello", "do the slice")
    assert known.said_numbers == (None, 412)
    assert known.answered == "Here is the answer."
    assert known.said_shown == (MESSAGE_RECORD, DIALOG_RECORD)
    assert known.decided == ("Run the tests first.",)
    prompt = prompt_of(known)
    for part in ("- said 411", "#7 [all]", "Be brief.", "- Run the tests first."):
        assert part in prompt


def test_a_settled_verdict_has_both_quotes() -> None:
    ask = _Asked(Judgement(Verdict.SETTLED, "Commit it.", standing=7, said=411))

    reply = judge_hand_off(_known(), "sonnet", 12, ask)

    assert ask.asked == [(prompt_of(_known()), "sonnet", 12)]
    assert reply == ModelReply(
        Judgement(
            Verdict.SETTLED,
            "Commit it.",
            standing=7,
            said=411,
            quotes=standing_quote(ANSWER) + said_quote(DIALOG_RECORD),
        ),
        0.02,
        1.5,
    )


def test_a_verdict_for_the_user_keeps_its_reason() -> None:
    ask = _Asked(Judgement(Verdict.FOR_PM, "Only they can say."))

    judgement = judge_hand_off(_known(), "sonnet", 12, ask).judgement

    assert judgement == Judgement(Verdict.FOR_PM, "Only they can say.")


def test_a_number_that_was_not_shown_is_no_number() -> None:
    ask = _Asked(Judgement(Verdict.SETTLED, "Commit it.", standing=8, said=999))

    judgement = judge_hand_off(_known(), "sonnet", 12, ask).judgement

    assert judgement == Judgement(Verdict.SETTLED, "Commit it.")


def test_a_long_text_is_cut_and_its_quote_is_not() -> None:
    long = "x" * (CASE_TEXT_MAX_CHARS + 5)
    ask = _Asked(Judgement(Verdict.SETTLED, long, standing=7))

    judgement = judge_hand_off(_known(), "sonnet", 12, ask).judgement

    assert judgement.text == "x" * CASE_TEXT_MAX_CHARS
    assert judgement.decision.endswith(standing_quote(ANSWER))


def test_a_model_that_fails_fails_the_judgement() -> None:
    def fails(_prompt: str, _model: str, _seconds: float) -> ModelReply:
        raise StandInError("the model call exited 1: limit")

    with pytest.raises(StandInError, match="limit"):
        judge_hand_off(_known(), "sonnet", 12, fails)


def test_an_input_kept_as_json_gives_the_same_prompt() -> None:
    known = _known()

    kept = json.dumps(known.model_dump(mode="json"))
    read = JudgeInput.model_validate(json.loads(kept))

    assert read == known
    assert prompt_of(read) == prompt_of(known)
    assert read.said == known.said


def test_a_reply_with_no_verdict_is_a_failed_call_with_its_cost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    said_nothing = printed(result="I would commit.", total_cost_usd=0.03)
    install_claude(tmp_path / "stub", monkeypatch, Rule(said_nothing))

    with pytest.raises(StandInError, match="no JSON object") as raised:
        ask_model("Shall I?", "sonnet", 30)

    assert raised.value.cost_usd == 0.03


def test_the_hooks_call_is_in_an_empty_directory_that_goes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stub = install_claude(tmp_path / "stub", monkeypatch, Rule(printed()))

    reply = ask_model("Shall I?", "sonnet", 30)

    assert reply.judgement.text == "Run the review."
    [call] = stub.calls
    assert call.files == []
    assert not Path(call.directory).exists()
    assert call.option("--max-budget-usd") is None


def test_a_call_with_a_directory_and_a_limit_has_both(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stub = install_claude(tmp_path / "stub", monkeypatch, Rule(printed()))
    work = tmp_path / "work"
    work.mkdir()

    ask_model("Shall I?", "sonnet", 30, cwd=work, max_cost_usd=1)

    [call] = stub.calls
    assert Path(call.directory) == work.resolve()
    assert call.option("--max-budget-usd") == "1"
    assert work.is_dir()
