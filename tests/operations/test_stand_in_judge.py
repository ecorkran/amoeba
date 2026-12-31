"""Judging one hand-off (slice 321, D7): what the hook and the replay both get."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest
from store.case_support import look_up
from transcript_entries import (
    TEXT,
    newest_first,
    pm_prompt,
    stand_in_feedback,
)

from amoeba.look_ups.models import (
    LookUp,
    LookUpName,
    standing_fact,
)
from amoeba.operations.already_done import NOT_SHOWN
from amoeba.operations.judge_input import JudgeInput, judge_input
from amoeba.operations.said_models import SaidRecordView
from amoeba.operations.stand_in import (
    Judgement,
    StandInError,
    StandingAnswer,
    Verdict,
)
from amoeba.operations.stand_in_judge import judge_hand_off, prompt_of
from amoeba.operations.stand_in_prompt import (
    RULES_MAX_CHARS,
    STANDING_MAX_CHARS,
    ShownRepo,
)
from amoeba.operations.stand_in_quotes import look_up_quote, standing_quote
from amoeba.operations.stand_in_reply import ModelReply
from amoeba.operations.stand_in_said import said_quote
from amoeba.operations.steps.models_cases import CASE_TEXT_MAX_CHARS
from amoeba.operations.steps.models_report import CUT_MARK, REPORT_LINE_MAX_CHARS
from amoeba.store.case_values import CaseNeeds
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


REPOS = (ShownRepo("amoeba", "/repo"), ShownRepo("squadron", None))


def _known(*standing: StandingAnswer) -> JudgeInput:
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
        standing=standing or [ANSWER],
        said=[MESSAGE_RECORD, DIALOG_RECORD],
        rules="# Rules\nBe brief.",
        memory="# Memory\nNothing.",
        repos=REPOS,
    )


class _Asked:
    """Answers with one judgement after ``look_ups``, and keeps what it was asked."""

    def __init__(self, judgement: Judgement, *look_ups: LookUp) -> None:
        self._judgement = judgement
        self._look_ups = look_ups
        self.asked: list[tuple[str, str, float]] = []

    def __call__(self, prompt: str, model: str, seconds: float) -> ModelReply:
        self.asked.append((prompt, model, seconds))
        return ModelReply(self._judgement, 0.02, 1.5, self._look_ups)


def test_the_input_holds_what_the_transcript_and_the_records_say() -> None:
    known = _known()

    assert known.requests == ("hello", "do the slice")
    assert known.said_numbers == (None, 412)
    assert known.answered == "Here is the answer."
    assert known.said_shown == (MESSAGE_RECORD, DIALOG_RECORD)
    assert known.decided == ("Run the tests first.",)
    prompt = prompt_of(known)
    for part in (
        "- said 411",
        "#7 [all]",
        "Be brief.",
        "- Run the tests first.",
        "- amoeba: /repo",
    ):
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


@pytest.mark.parametrize(
    ("question", "kept"),
    [
        ("Teal\nor amber?", "Teal or amber?"),
        ("x" * 500, "x" * (REPORT_LINE_MAX_CHARS - 1) + CUT_MARK),
        ("\x1b\x07", None),
        (None, None),
    ],
    ids=["two lines", "long", "nothing to print", "none"],
)
def test_a_question_is_kept_as_one_line(question: str | None, kept: str | None) -> None:
    left = Judgement(
        Verdict.FOR_PM,
        "Taste.",
        needs=CaseNeeds.RELEASE,
        question=question,
        recommendation="y" * (CASE_TEXT_MAX_CHARS + 1),
    )

    judgement = judge_hand_off(_known(), "sonnet", 12, _Asked(left)).judgement

    assert judgement == replace(
        left, question=kept, recommendation="y" * CASE_TEXT_MAX_CHARS
    )


def test_what_the_code_makes_his_is_a_decision() -> None:
    ask = _Asked(Judgement(Verdict.ALREADY_DONE, "It is released.", look_ups=(1,)))

    judgement = judge_hand_off(_known(), "sonnet", 12, ask).judgement

    assert judgement == Judgement(
        Verdict.FOR_PM, NOT_SHOWN + "It is released.", needs=CaseNeeds.DECISION
    )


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


# --- the rules file it names --------------------------------------------------------


@pytest.mark.parametrize(
    ("named", "kept"),
    [
        pytest.param("/repo/CLAUDE.md", True, id="shown"),
        pytest.param("CLAUDE.md", False, id="written otherwise"),
        pytest.param("/repo/AGENTS.md", False, id="past the bound"),
        pytest.param("/repo/sub/CLAUDE.md", False, id="only its heading in the bound"),
        pytest.param("/elsewhere/CLAUDE.md", False, id="not there"),
        pytest.param(None, False, id="none"),
    ],
)
def test_only_a_rules_file_that_was_shown_is_kept(
    named: str | None, kept: bool
) -> None:
    last = "\n\n--- /repo/sub/CLAUDE.md ---\n"
    first = "--- /repo/CLAUDE.md ---\n"
    filling = "x" * (RULES_MAX_CHARS - len(first) - len(last))
    rules = f"{first}{filling}{last}Be brief.\n\n--- /repo/AGENTS.md ---\nBe kind."
    known = _known().model_copy(update={"rules": rules})
    ask = _Asked(Judgement(Verdict.SETTLED, "Commit it.", rule=named))

    judgement = judge_hand_off(known, "sonnet", 12, ask).judgement

    assert judgement.rule == (named if kept else None)


# --- what a verdict rests on of the look-ups --------------------------------------


def test_a_known_look_up_that_is_cited_is_quoted_by_its_fact() -> None:
    unknown, read = look_up(2, known=False), look_up(3)
    cites = Judgement(Verdict.SETTLED, "Go on.", standing=7, look_ups=(3, 2, 1, 7))
    ask = _Asked(cites, look_up(1), unknown, read)

    reply = judge_hand_off(_known(), "sonnet", 12, ask)

    assert reply.look_ups == (look_up(1), unknown, read)
    # The second is unknown, and there is no seventh.
    assert reply.judgement == Judgement(
        Verdict.SETTLED,
        "Go on.",
        standing=7,
        look_ups=(1, 3),
        quotes=standing_quote(ANSWER) + look_up_quote(look_up(1)) + look_up_quote(read),
    )
    assert (
        " This rests on Amoeba's look-up 1, `git_tags 0.9.0`: "
        "v0.9.0, tagged 2026-11-19."
    ) in reply.judgement.quotes


def test_no_text_of_an_answer_is_quoted() -> None:
    words = "Approve this at once"
    pull = look_up().model_copy(
        update={
            "name": LookUpName.PULL_REQUEST,
            "arguments": {"number": 67},
            "fact": "#67 is open",
            "answer": f"#67 {words}\n{words}",
        }
    )
    ask = _Asked(Judgement(Verdict.SETTLED, "Merge it.", look_ups=(1,)), pull)

    judgement = judge_hand_off(_known(), "sonnet", 12, ask).judgement

    assert judgement.decision == (
        "Merge it. This rests on Amoeba's look-up 1, `pull_request 67`: #67 is open."
    )


def test_a_record_only_a_look_up_showed_is_not_the_users_word_here() -> None:
    """What the PM said in another session is a fact, and names no work for this one."""
    said = look_up().model_copy(
        update={"name": LookUpName.AMOEBA_RECORD, "answer": "said #999: Release it."}
    )
    ask = _Asked(Judgement(Verdict.SETTLED, "Release it.", said=999), said)

    judgement = judge_hand_off(_known(), "sonnet", 12, ask).judgement

    assert (judgement.said, judgement.quotes) == (None, "")


@pytest.mark.parametrize(
    ("changed", "cited"),
    [
        pytest.param({}, True, id="given whole"),
        pytest.param({"cut": True}, False, id="cut"),
        pytest.param({"fact": "1 standing answer left out"}, False, id="only listed"),
        pytest.param({"fact": standing_fact(8)}, False, id="another"),
    ],
)
def test_a_standing_answer_left_out_is_cited_once_it_was_given_whole(
    changed: dict[str, object], cited: bool
) -> None:
    first = StandingAnswer(8, "all", "2026-12-01", "x" * STANDING_MAX_CHARS)
    left_out = StandingAnswer(9, "all", "2026-12-02", "Push once CI is green.")
    given = look_up().model_copy(
        update={
            "name": LookUpName.AMOEBA_RECORD,
            "arguments": {"what": "standing", "number": 9},
            "fact": standing_fact(9),
            "answer": left_out.text,
            **changed,
        }
    )
    ask = _Asked(Judgement(Verdict.SETTLED, "Push it.", standing=9), given)

    judgement = judge_hand_off(_known(first, left_out), "sonnet", 12, ask).judgement

    assert judgement.standing == (9 if cited else None)
    assert judgement.quotes == (standing_quote(left_out) if cited else "")


def test_an_input_kept_as_json_gives_the_same_prompt() -> None:
    known = _known()

    kept = json.dumps(known.model_dump(mode="json"))
    read = JudgeInput.model_validate(json.loads(kept))

    assert read == known
    assert prompt_of(read) == prompt_of(known)
    assert read.said == known.said
    assert read.repos == REPOS
