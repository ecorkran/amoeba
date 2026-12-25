"""The child of ``report-turn``: what it sends, asks again and logs (381, D3)."""

from __future__ import annotations

import os
import socket
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from cf_fixtures import DEFAULT_WORKTREE, OUTSIDE_ANY_PROJECT, fake_cf_run
from hub.in_process_hub import InProcessHub

from amoeba.cli.report_turn_command import (
    CONVERSATION_MALFORMED,
    CONVERSATION_MISSING,
    HOOK_RETRY_SECONDS,
    NO_SESSION_REASON,
    REPORT_ENV_VAR,
    Sending,
    run_report_turn,
)
from amoeba.client.client_file import load_client_file, write_client_file
from amoeba.config.home import state_layout
from amoeba.hub import calls
from amoeba.operations.here import CfRun
from amoeba.wire.times import TICK_TIMES, DoorTimes
from cli.report_turn_support import (
    CAPTURED_SESSION,
    MARKER,
    conversation_on,
    files_holding,
    give_report,
    joined_hub,
    list_session,
    report_log,
    shown_on,
)

CF = fake_cf_run(DEFAULT_WORKTREE)
BAD_ID = "XQZBADIDXQZ"


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with joined_hub(tmp_path) as serving:
        yield serving


class _Sleeps:
    """The child's waits, none of them waited for. ``on_sleep`` runs at each."""

    def __init__(self, on_sleep: Callable[[int], None] = lambda count: None) -> None:
        self.slept: list[float] = []
        self._on_sleep = on_sleep

    def __call__(self, seconds: float) -> None:
        self.slept.append(seconds)
        self._on_sleep(len(self.slept))


def _send(
    cf_run: CfRun = CF, sleeps: _Sleeps | None = None, times: DoorTimes = TICK_TIMES
) -> list[float]:
    """Run the child; the waits it made."""
    waited = sleeps or _Sleeps()
    code = run_report_turn(
        send=True, cf_run=cf_run, sending=Sending(times=times, sleep=waited)
    )
    assert code == 0
    return waited.slept


def _failed_line() -> dict[str, Any]:
    [line] = report_log()
    assert (line["session"], line["outcome"]) == (CAPTURED_SESSION, "failed")
    return line


def test_a_report_is_recorded_for_the_session_of_its_client(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    list_session(hub)
    give_report(monkeypatch)

    assert _send() == []

    assert shown_on(hub) == ("working", MARKER)
    assert conversation_on(hub) == CAPTURED_SESSION
    assert report_log() == []
    assert REPORT_ENV_VAR not in os.environ


@pytest.mark.parametrize(
    ("named", "reason"),
    [
        (None, CONVERSATION_MISSING),
        ("", CONVERSATION_MALFORMED),
        (f"{BAD_ID} no id", CONVERSATION_MALFORMED),
    ],
)
def test_a_report_without_a_usable_conversation_is_sent_and_logged(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch, named: str | None, reason: str
) -> None:
    list_session(hub)
    give_report(monkeypatch, session=named)

    assert _send() == []

    assert shown_on(hub) == ("working", MARKER)
    assert conversation_on(hub) is None
    assert report_log() == [
        {"session": None, "outcome": "no_conversation", "reason": reason}
    ]
    assert files_holding(BAD_ID) == []


def test_a_malformed_conversation_is_not_in_the_line_of_a_failed_report(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    hub.stop()
    give_report(monkeypatch, session=f"{BAD_ID} no id")

    _send()

    [line] = report_log()
    assert (line["session"], line["outcome"]) == (None, "failed")
    assert files_holding(BAD_ID) == []


def test_a_prompt_before_the_first_tick_is_recorded_by_a_later_try(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    give_report(monkeypatch, line=None)

    def tick_at_the_second(count: int) -> None:
        if count == 2:
            list_session(hub)

    assert _send(sleeps=_Sleeps(tick_at_the_second)) == [1.0, 2.0]

    assert shown_on(hub) == ("working", None)
    assert report_log() == []


def test_a_member_with_no_session_is_a_no_session_line(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    give_report(monkeypatch)

    assert _send() == list(HOOK_RETRY_SECONDS)

    assert report_log() == [
        {
            "session": CAPTURED_SESSION,
            "outcome": "no_session",
            "reason": NO_SESSION_REASON,
        }
    ]


def test_a_repo_that_is_no_member_is_one_attempt_and_no_line(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    give_report(monkeypatch)

    assert _send(fake_cf_run(OUTSIDE_ANY_PROJECT)) == []

    assert report_log() == []


def test_a_superseded_report_is_no_line(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    list_session(hub)
    give_report(monkeypatch, state="working", line=None, hook_order=200)
    _send()
    give_report(monkeypatch, state="waiting", hook_order=100)

    assert _send() == []

    assert shown_on(hub) == ("working", None)
    assert report_log() == []


def test_a_stopped_hub_is_one_failed_line_and_no_other_try(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    hub.stop()
    give_report(monkeypatch)

    assert _send() == []

    assert "HubUnreachableError" in _failed_line()["reason"]
    assert files_holding(MARKER) == []


def test_a_hub_that_never_answers_is_given_up_on_after_one_attempt(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert Sending().times is TICK_TIMES
    layout = state_layout()
    client = load_client_file(layout.client_file, layout.pinned_cert)
    give_report(monkeypatch)
    with socket.create_server(("127.0.0.1", 0)) as silent:
        address = f"127.0.0.1:{silent.getsockname()[1]}"
        write_client_file(
            layout.client_file, client.model_copy(update={"address": address})
        )
        short = DoorTimes(connect_seconds=0.2, read_seconds=0.2, retry_seconds=0.0)

        assert _send(times=short) == []

    assert "HubUnreachableError" in _failed_line()["reason"]


def test_a_refusal_is_one_failed_line_without_the_reports_line(
    hub: InProcessHub, monkeypatch: pytest.MonkeyPatch
) -> None:
    older = tuple(name for name in calls.STEP_CALLS if name != "session_report")
    monkeypatch.setattr(calls, "STEP_CALLS", older)
    give_report(monkeypatch)

    assert _send() == []

    assert "HubRefusedError" in _failed_line()["reason"]
    assert files_holding(MARKER) == []


def test_an_unexpected_error_is_its_class_name_alone(
    hub: InProcessHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    give_report(monkeypatch)

    def broken(*_args: object, **_kwargs: object) -> Any:
        raise RuntimeError(MARKER)

    _send(broken)

    assert _failed_line()["reason"] == "RuntimeError"
    assert files_holding(MARKER) == []
    assert capsys.readouterr() == ("", "")


def test_a_child_given_no_report_says_so(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(REPORT_ENV_VAR, raising=False)

    _send()

    [line] = report_log()
    assert (line["session"], line["outcome"]) == (None, "failed")
    assert REPORT_ENV_VAR in line["reason"]
