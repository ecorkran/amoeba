"""The review gate and the open decisions of a slice (slice 325, D4), on what Context
Forge 0.19.39 printed."""

from __future__ import annotations

import subprocess
from collections.abc import Sequence
from pathlib import Path

import pytest

from amoeba.upstream.context_forge.gate_read import (
    GateOpen,
    GateRefused,
    read_gate,
    read_open_decisions,
)
from amoeba.upstream.context_forge.target_read import ReadFailure

RECORDED = Path(__file__).parents[2] / "fixtures" / "cf" / "gate"
CHECKOUT = Path("/home/user/demo")
TIMEOUT = 5.0


class _Cf:
    """Gives one answer and keeps what was run, and where."""

    def __init__(self, exit_code: int, stdout: str = "", stderr: str = "") -> None:
        self.answer = (exit_code, stdout, stderr)
        self.ran: list[tuple[list[str], object]] = []

    def __call__(
        self, argv: Sequence[str], **kwargs: object
    ) -> subprocess.CompletedProcess[str]:
        self.ran.append((list(argv), kwargs["cwd"]))
        return subprocess.CompletedProcess(list(argv), *self.answer)


def _recorded(name: str) -> str:
    return (RECORDED / name).read_text(encoding="utf-8")


def _times_out(argv: Sequence[str], **_: object) -> subprocess.CompletedProcess[str]:
    raise subprocess.TimeoutExpired(list(argv), TIMEOUT)


def _gate(run: _Cf) -> GateOpen | GateRefused | ReadFailure:
    return read_gate(
        CHECKOUT,
        "cf-1",
        phase=5,
        slice_stem="101-slice.refused",
        run=run,
        timeout_seconds=TIMEOUT,
    )


def _decisions(run: _Cf) -> tuple[str, ...] | ReadFailure:
    return read_open_decisions(
        CHECKOUT, "cf-1", design_file="a.md", run=run, timeout_seconds=TIMEOUT
    )


def test_a_pass_is_open_and_the_call_names_the_phase_and_the_stem() -> None:
    cf = _Cf(0, _recorded("open.stdout.json"), _recorded("open.stderr.txt"))

    assert _gate(cf) == GateOpen()
    argv = "cf build --phase 5 --instruction 5 --slice 101-slice.refused --json -p cf-1"
    assert cf.ran == [(argv.split(), CHECKOUT)]


def test_a_refusal_has_the_gates_message() -> None:
    gate = _gate(_Cf(1, stderr=_recorded("refused.stderr.txt")))

    assert isinstance(gate, GateRefused)
    assert gate.message.startswith("Cannot build Phase 5: Task Breakdown: Review")
    assert gate.message.endswith("101-review.slice.refused.md).")


@pytest.mark.parametrize(
    "stderr",
    [
        '{"error":true,"code":"REVIEW_GATE_BLOCKED","message":"no review"}',
        'a\n{b}\n  {"code": "REVIEW_GATE_BLOCKED",\n   "message": "no review"}\nend',
        '{"code":"NOTE"}\r\n{"code":"REVIEW_GATE_BLOCKED","message":"no review"}\r\n',
    ],
)
def test_a_refusal_is_found_whatever_lines_stand_around_it(stderr: str) -> None:
    assert _gate(_Cf(1, stderr=stderr)) == GateRefused("no review")


@pytest.mark.parametrize(
    ("stderr", "said"),
    [
        (_recorded("other_error.stderr.txt"), "no slice index in slice '101'"),
        ("cf: no such command", "no such command"),
        ("", "exited 1"),
    ],
)
def test_any_other_failure_is_no_answer(stderr: str, said: str) -> None:
    gate = _gate(_Cf(1, stderr=stderr))

    assert isinstance(gate, ReadFailure)
    assert said in gate.detail


def test_a_call_that_takes_too_long_is_no_answer() -> None:
    gate = read_gate(
        CHECKOUT,
        "cf-1",
        phase=6,
        slice_stem="101-slice.refused",
        run=_times_out,
        timeout_seconds=TIMEOUT,
    )
    decisions = read_open_decisions(
        CHECKOUT,
        "cf-1",
        design_file="a.md",
        run=_times_out,
        timeout_seconds=TIMEOUT,
    )

    assert isinstance(gate, ReadFailure)
    assert isinstance(decisions, ReadFailure)


def test_the_open_decisions_of_a_design_are_given_by_name() -> None:
    cf = _Cf(1, _recorded("validate_two_open.json"))

    assert _decisions(cf) == (
        "D1 — Where the notes are kept",
        "D3 — Who may read them",
    )
    argv = "cf validate design a.md --json -p cf-1"
    assert cf.ran == [(argv.split(), CHECKOUT)]


def test_a_design_that_leaves_nothing_open_has_none() -> None:
    assert _decisions(_Cf(0, _recorded("validate_none_open.json"))) == ()


def test_a_design_that_only_lacks_a_section_leaves_nothing_open() -> None:
    lacking = '{"files": [{"pass": false, "missing": ["## Overview"], "pending": []}]}'

    assert _decisions(_Cf(1, lacking)) == ()


@pytest.mark.parametrize(
    "cf",
    [
        _Cf(2, stderr='{"error":true,"code":"UNKNOWN","message":"no such file: a.md"}'),
        _Cf(0, "no json"),
        _Cf(0, "{}"),
        _Cf(1, '{"files": [{"pass": false}]}'),
    ],
)
def test_a_validation_that_says_something_else_is_no_answer(cf: _Cf) -> None:
    assert isinstance(_decisions(cf), ReadFailure)
