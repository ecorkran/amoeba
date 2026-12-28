"""The turn's end as the stand-in reports it (slice 381, D5)."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from broken_homes import BROKEN_HOMES
from ps_fakes import CLIENT_PID
from transcript_entries import (
    PEER_MESSAGE,
    TEXT,
    TOOL_USE,
    pm_prompt,
    stand_in_feedback,
)

from amoeba.cli import stand_in_command
from amoeba.cli.stand_in_command import StandInError
from amoeba.operations.stand_in import (
    CHILD_ENV_VAR,
    Judgement,
    StandingAnswer,
    Verdict,
)
from amoeba.operations.stand_in_reply import ModelReply
from amoeba.operations.steps.models_report import REPORT_LINE_MAX_CHARS
from cli.report_turn_support import (
    MARKER,
    SpawnedReports,
    files_holding,
    report_log,
)
from cli.stand_in_support import (
    HANDOFF,
    SESSION,
    asked,
    no_standing,
    run_stop,
    session_input,
    stub_model,
)

type Run = Callable[..., tuple[int, str, str]]


@pytest.fixture
def run(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> Run:
    def run_once(
        hook_input: dict[str, Any] | str, spawner: SpawnedReports
    ) -> tuple[int, str, str]:
        return run_stop(monkeypatch, capsys, hook_input, spawner)

    return run_once


def _model_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(_prompt: str, _model: str, _seconds: float) -> ModelReply:
        raise StandInError("the model call timed out")

    monkeypatch.setattr(stand_in_command, "ask_model", fail)
    monkeypatch.setattr(stand_in_command, "gather_standing", no_standing)


def test_a_question_in_a_session_the_pm_asked_nothing_of_is_waiting(
    run: Run, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    prompts = stub_model(monkeypatch, Judgement(Verdict.SETTLED, "x"))
    session = session_input(tmp_path, PEER_MESSAGE, TEXT)
    message = f"The fix is in.\n\n{HANDOFF}\nThe tests pass."
    spawned = SpawnedReports()

    code, out, _ = run({**session, "last_assistant_message": message}, spawned)

    assert (code, out, prompts) == (0, "", [])
    assert spawned.said() == [("waiting", HANDOFF)]
    [report] = spawned.reports
    assert (report["client_process"], report["session"]) == (CLIENT_PID, SESSION)
    [(_, cwd, _)] = spawned.calls
    assert cwd == tmp_path


def test_a_settled_turn_is_working_with_the_decisions_first_line(
    run: Run, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it.\nThen commit."))
    spawned = SpawnedReports()

    _, out, _ = run({**asked(tmp_path), "last_assistant_message": HANDOFF}, spawned)

    assert json.loads(out)["decision"] == "block"
    assert spawned.said() == [("working", "Run it.")]


def test_the_users_words_a_decision_quotes_are_not_in_the_report(
    run: Run, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it.", standing=1))
    answer = StandingAnswer(number=1, reach="all", given="2026-12-01", text=MARKER)

    def one_answer(_cwd: Path) -> tuple[StandingAnswer, ...]:
        return (answer,)

    monkeypatch.setattr(stand_in_command, "gather_standing", one_answer)
    spawned = SpawnedReports()

    _, out, _ = run({**asked(tmp_path), "last_assistant_message": HANDOFF}, spawned)

    assert MARKER in out
    assert spawned.said() == [("working", "Run it.")]


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        (HANDOFF, ("waiting", HANDOFF)),
        ("\nDone.\nTests pass.", ("idle", "Done.")),
    ],
    ids=["for_the_pm", "nothing_handed_over"],
)
def test_a_turn_that_ends_reports_the_closing_messages_own_line(
    run: Run,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    message: str,
    expected: tuple[str, str],
) -> None:
    stub_model(monkeypatch, Judgement(Verdict.FOR_PM, "It spends money."))
    spawned = SpawnedReports()

    code, out, _ = run({**asked(tmp_path), "last_assistant_message": message}, spawned)

    assert (code, out) == (0, "")
    assert spawned.said() == [expected]


def test_a_question_after_a_declined_decision_is_waiting(
    run: Run, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    prompts = stub_model(monkeypatch, Judgement(Verdict.SETTLED, "x"))
    session = session_input(
        tmp_path,
        pm_prompt("Design slice 432.", "p1"),
        TOOL_USE,
        stand_in_feedback("Run the review."),
        TEXT,
    )
    spawned = SpawnedReports()

    run(
        {**session, "last_assistant_message": HANDOFF, "stop_hook_active": True},
        spawned,
    )

    assert prompts == []
    assert spawned.said() == [("waiting", HANDOFF)]


def test_a_failed_model_call_on_a_question_is_waiting(
    run: Run, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _model_fails(monkeypatch)
    spawned = SpawnedReports()

    result = run({**asked(tmp_path), "last_assistant_message": HANDOFF}, spawned)

    assert result == (1, "", "amoeba stand-in: the model call timed out\n")
    assert spawned.said() == [("waiting", HANDOFF)]


def test_an_error_nobody_expected_is_raised_after_the_report(
    run: Run, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def broken(_hook_input: dict[str, Any]) -> Judgement | None:
        raise RuntimeError("a bug")

    monkeypatch.setattr(stand_in_command, "judge", broken)
    spawned = SpawnedReports()

    with pytest.raises(RuntimeError, match="a bug"):
        run({**asked(tmp_path), "last_assistant_message": HANDOFF}, spawned)

    assert spawned.said() == [("waiting", HANDOFF)]


def test_a_closing_message_that_cannot_be_read_is_idle_with_no_line(
    run: Run, tmp_path: Path
) -> None:
    spawned = SpawnedReports()

    code, _, err = run({"session_id": SESSION, "cwd": str(tmp_path)}, spawned)

    assert (code, len(err.splitlines())) == (1, 1)
    assert spawned.said() == [("idle", None)]


def test_a_last_line_of_5000_characters_is_cut_to_200(
    run: Run, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    stub_model(monkeypatch, Judgement(Verdict.FOR_PM, "His."))
    spawned = SpawnedReports()
    message = "Done.\nWant me to " + "x" * 5_000

    run({**asked(tmp_path), "last_assistant_message": message}, spawned)

    [(state, line)] = spawned.said()
    assert state == "waiting"
    assert line is not None
    assert line.startswith("Want me to x")
    assert (len(line), line[-1]) == (REPORT_LINE_MAX_CHARS, "…")


def test_input_that_is_not_json_and_the_judges_own_session_report_nothing(
    run: Run, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    spawned = SpawnedReports()
    code, _, _ = run("not json", spawned)
    monkeypatch.setenv(CHILD_ENV_VAR, "1")
    run({**asked(tmp_path), "last_assistant_message": HANDOFF}, spawned)

    assert code == 1
    assert spawned.calls == []


# --- a report that fails changes nothing --------------------------------------------


@pytest.mark.parametrize("log_writable", [True, False], ids=["log", "no_log"])
@pytest.mark.parametrize("model", ["settles", "fails"])
def test_a_child_that_cannot_start_changes_nothing_the_hook_says(
    run: Run,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    model: str,
    log_writable: bool,
) -> None:
    if model == "settles":
        stub_model(monkeypatch, Judgement(Verdict.SETTLED, "Run it."))
    else:
        _model_fails(monkeypatch)
    hook_input = {**asked(tmp_path), "last_assistant_message": MARKER + HANDOFF}
    expected = run(hook_input, SpawnedReports())
    if not log_writable:

        def full_disk(*_args: object) -> None:
            raise OSError("disk full")

        monkeypatch.setattr("amoeba.cli.report_turn_command.append_day_line", full_disk)

    result = run(hook_input, SpawnedReports(OSError(MARKER)))

    assert result == expected
    assert [line["outcome"] for line in report_log()] == ["failed"] * log_writable
    assert [path for path in files_holding(MARKER) if "report" in path.parts] == []


@pytest.mark.parametrize("broken", BROKEN_HOMES)
def test_a_home_that_cannot_be_found_adds_no_stderr_line_of_the_reports(
    run: Run, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, broken: str
) -> None:
    hook_input = {**asked(tmp_path), "last_assistant_message": "Done."}
    BROKEN_HOMES[broken](monkeypatch)
    spawned = SpawnedReports()

    # Nothing is handed over, so the stand-in itself never needs the home.
    assert run(hook_input, spawned) == (0, "", "")
    assert spawned.calls == []
