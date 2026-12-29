"""``read_review`` on what the real ``sq review show --json`` printed (322, D2)."""

from __future__ import annotations

from pathlib import Path

import pytest
from look_ups.support import Answer, put_on_path

from amoeba.upstream.squadron.review_file import Review, ReviewProblem, read_review

RECORDED = Path(__file__).parents[2] / "fixtures" / "squadron" / "review_show.json"
FILE = Path("/work/repo/321-review.code.replay.md")


def _read(seconds: float = 8.0) -> Review | ReviewProblem:
    return read_review(FILE, timeout_seconds=seconds)


def test_the_type_and_the_verdict(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    sq = put_on_path(monkeypatch, tmp_path, "sq", Answer((), RECORDED.read_text()))

    assert _read() == Review("code", "CONCERNS")
    assert [call["args"] for call in sq.calls] == [
        ["review", "show", "--json", str(FILE)]
    ]


def test_a_review_that_came_to_no_verdict(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    printed = '{"review_type": "code", "verdict": null}'
    put_on_path(monkeypatch, tmp_path, "sq", Answer((), printed))

    assert _read() == Review("code", None)


@pytest.mark.parametrize(
    ("answer", "problem"),
    [
        (Answer((), err="Error: no such file", code=1), ReviewProblem.FAILED),
        (Answer((), "no JSON"), ReviewProblem.NOT_UNDERSTOOD),
        (Answer((), '{"verdict": "PASS"}'), ReviewProblem.NOT_UNDERSTOOD),
        (Answer((), wait=30.0), ReviewProblem.TOO_SLOW),
    ],
)
def test_a_review_that_cannot_be_read(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    answer: Answer,
    problem: ReviewProblem,
) -> None:
    put_on_path(monkeypatch, tmp_path, "sq", answer)

    assert _read(0.5 if answer.wait else 8.0) is problem


def test_with_no_sq(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("PATH", str(tmp_path))

    assert _read() is ReviewProblem.NO_PROGRAM
