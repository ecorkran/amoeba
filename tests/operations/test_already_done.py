"""The verdict that something is already done, and what can show it (slice 322, D7)."""

from __future__ import annotations

import json
import re

import pytest
from store.case_support import look_up

from amoeba.look_ups.models import LookUp, LookUpName
from amoeba.operations.already_done import NOT_SHOWN, SHOWN_BY, Done
from amoeba.operations.judge_input import JudgeInput, judge_input
from amoeba.operations.stand_in import (
    Judgement,
    Verdict,
    read_verdict,
)
from amoeba.operations.stand_in_judge import judge_hand_off
from amoeba.operations.stand_in_prompt import instructions
from amoeba.operations.stand_in_quotes import look_up_quote
from amoeba.operations.stand_in_reply import ModelReply
from amoeba.operations.steps.models_cases import CASE_TEXT_MAX_CHARS

TEXT = "Version 0.9.0 is released."


def _known() -> JudgeInput:
    return judge_input(
        [],
        "Release 0.9.0?",
        "/repo",
        standing=[],
        said=[],
        rules="",
        memory="",
        repos=(),
    )


def _of(name: LookUpName, number: int = 1, *, known: bool = True) -> LookUp:
    return look_up(number, known=known).model_copy(update={"name": name})


def _judged(said: Judgement, *look_ups: LookUp) -> Judgement:
    def ask(_prompt: str, _model: str, _seconds: float) -> ModelReply:
        return ModelReply(said, 0.02, 1.5, look_ups)

    return judge_hand_off(_known(), "sonnet", 12, ask).judgement


def _claims(done: Done | None, *cited: int, text: str = TEXT) -> Judgement:
    return Judgement(Verdict.ALREADY_DONE, text, look_ups=cited, done=done)


@pytest.mark.parametrize(
    ("done", "name"),
    [(done, name) for done, names in SHOWN_BY.items() for name in sorted(names)],
)
def test_what_a_look_up_can_show_is_already_done(done: Done, name: LookUpName) -> None:
    shows = _of(name)

    judgement = _judged(_claims(done, 1), shows)

    assert judgement == Judgement(
        Verdict.ALREADY_DONE,
        TEXT,
        look_ups=(1,),
        quotes=look_up_quote(shows),
        done=done,
    )


@pytest.mark.parametrize(
    ("claimed", "made"),
    [
        pytest.param(_claims(Done.RELEASE), _of(LookUpName.GIT_TAGS), id="none cited"),
        pytest.param(
            _claims(Done.RELEASE, 2), _of(LookUpName.GIT_TAGS), id="none of that number"
        ),
        pytest.param(
            _claims(Done.RELEASE, 1),
            _of(LookUpName.GIT_TAGS, known=False),
            id="only an unknown one",
        ),
        pytest.param(
            _claims(Done.RELEASE, 1),
            _of(LookUpName.GIT_BRANCHES),
            id="one that cannot show it",
        ),
        pytest.param(_claims(None, 1), _of(LookUpName.GIT_TAGS), id="nothing named"),
    ],
)
def test_what_no_look_up_shows_is_the_users(claimed: Judgement, made: LookUp) -> None:
    judgement = _judged(claimed, made)

    assert (judgement.verdict, judgement.text, judgement.done) == (
        Verdict.FOR_PM,
        f"Not shown by a look-up: {TEXT}",
        None,
    )


def test_one_that_shows_it_is_enough_beside_others() -> None:
    made = (_of(LookUpName.PUBLISHED, 1, known=False), _of(LookUpName.GIT_TAGS, 2))

    judgement = _judged(_claims(Done.RELEASE, 1, 2), *made)

    assert (judgement.verdict, judgement.look_ups) == (Verdict.ALREADY_DONE, (2,))


def test_a_long_text_that_is_not_shown_still_fits_a_case() -> None:
    judgement = _judged(_claims(Done.RELEASE, text="x" * CASE_TEXT_MAX_CHARS))

    assert len(judgement.text) == CASE_TEXT_MAX_CHARS
    assert judgement.text.startswith(f"{NOT_SHOWN}x")


@pytest.mark.parametrize(
    ("given", "done"),
    [
        ({"done": "release"}, Done.RELEASE),
        ({"done": " Release "}, Done.RELEASE),
        ({"done": "deploy"}, None),
        ({"done": None}, None),
        ({"done": ["release"]}, None),
        ({}, None),
    ],
)
def test_what_is_done_is_read_leniently(
    given: dict[str, object], done: Done | None
) -> None:
    reply = {"verdict": "already_done", "text": TEXT, "look_ups": [1], **given}

    judgement = read_verdict(json.dumps(reply))

    assert judgement == Judgement(Verdict.ALREADY_DONE, TEXT, look_ups=(1,), done=done)


def test_only_that_verdict_says_what_is_done() -> None:
    reply = '{"verdict": "settled", "text": "Do B.", "done": "release"}'

    assert read_verdict(reply).done is None


def test_the_judge_is_told_of_every_row_of_the_table() -> None:
    (line,) = [
        line
        for line in instructions().splitlines()
        if line.startswith("It counts only with a look-up that can show it: ")
    ]
    rows = line.partition(": ")[2].split("; ")

    # "for a release git_tags, github_releases or published"
    words = [re.findall(r"\w+", row) for row in rows]
    assert {row[2]: set(row[3:]) - {"or"} for row in words} == SHOWN_BY
