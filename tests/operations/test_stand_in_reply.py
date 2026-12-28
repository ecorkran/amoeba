"""The judge's reply as Claude Code prints it: a real one, and what is no reply."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from amoeba.operations.stand_in import Judgement, Verdict, VerdictError
from amoeba.operations.stand_in_reply import (
    CallResult,
    ModelReply,
    cost_in,
    failure_words,
    read_reply,
    read_result,
)

PRINTED = (
    Path(__file__).parents[1] / "fixtures" / "claude" / "print_result.json"
).read_text(encoding="utf-8")


def _printed(*without: str, **changed: object) -> str:
    """The real object with fields changed or left out."""
    document: dict[str, Any] = json.loads(PRINTED)
    kept = {key: value for key, value in document.items() if key not in without}
    return json.dumps({**kept, **changed})


def test_a_real_reply_gives_the_verdict_the_cost_and_the_time() -> None:
    document = json.loads(PRINTED)

    assert read_reply(PRINTED) == ModelReply(
        Judgement(Verdict.SETTLED, "Run the review.", standing=4),
        cost_usd=document["total_cost_usd"],
        seconds=document["duration_ms"] / 1000,
    )


def test_a_reply_with_no_cost_or_time_is_read_without_them() -> None:
    reply = read_reply(_printed("total_cost_usd", "duration_ms"))

    assert reply.judgement.verdict is Verdict.SETTLED
    assert (reply.cost_usd, reply.seconds) == (None, None)


@pytest.mark.parametrize(
    ("output", "why"),
    [
        (_printed(is_error=True, result="You've hit your limit"), "hit your limit"),
        (_printed("result"), "no result object"),
        ('{"verdict": "settled", "text": "Run it."}', "no result object"),
        ("Execution error", "no result object"),
        ("[]", "no result object"),
        ("", "no result object"),
        (_printed(result="I would run it."), "no JSON object in the reply"),
    ],
)
def test_what_is_no_reply_is_a_failed_call(output: str, why: str) -> None:
    with pytest.raises(VerdictError, match=why):
        read_reply(output)


def test_any_text_is_a_result_though_it_is_no_verdict() -> None:
    printed = _printed(result="I would run it.", total_cost_usd=0.5, duration_ms=2500)

    assert read_result(printed) == CallResult("I would run it.", 0.5, 2.5)


def test_the_cost_is_read_when_there_is_one() -> None:
    assert cost_in(_printed("result", total_cost_usd=0.5)) == 0.5
    assert cost_in(_printed("total_cost_usd")) is None
    assert cost_in("Execution error") is None


def test_a_failed_calls_words_come_from_the_object_or_else_from_stderr() -> None:
    printed = _printed(is_error=True, result="You've hit your limit")

    assert failure_words(printed, "a warning") == "You've hit your limit"
    assert failure_words("", "no such model\n") == "no such model"
