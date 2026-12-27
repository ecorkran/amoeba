"""``amoeba session ID`` (slice 382, D2, D4): its text, its codes, and the same document
from every machine."""

from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import pytest
from hub_fixture import FIRST, SECOND, FixtureHub, two_machine_hub
from operations.session_page_rig import (
    ONE,
    ONES_TWIN,
    ask,
    open_run,
    page,
    put_runs_text,
    report,
    report_runs,
    say,
    tick,
)
from store.decision_support import CORE, NAMES, seed_programs
from store.user_message_support import write_message

from amoeba.cli.exit_codes import EXIT_OK, EXIT_REJECTED
from amoeba.cli.main import main
from amoeba.cli.render.session import (
    NEVER_REPORTED,
    NO_HOOKS,
    NO_WORDS,
    NOT_RUNNING,
    OLDER_NOT_SHOWN,
    YOUR_MESSAGES,
)
from amoeba.cli.render.user_message import QUESTION_LABEL
from amoeba.config.home import state_layout
from amoeba.operations.local_store import open_state_store
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.operations.said_models import SAID_NOTICE
from amoeba.operations.session_models import SESSION_LIST_LIMIT
from amoeba.store.store import Store
from amoeba.store.vocabulary import QuestionState, SessionState
from amoeba.wiring_results import result_document
from cli.cli_support import write_config

HERE = f"/work/{CORE}"
MARKUP = "<script>alert(1)</script> **bold**"
SLEPT = 10_000_000


def _now() -> datetime:
    return datetime.now(UTC)


@pytest.fixture
def store() -> Iterator[Store]:
    """This machine's own store, with a config; each command opens it again."""
    write_config()
    with open_state_store(state_layout()) as opened:
        seed_programs(opened)
        yield opened


def _run(capsys: pytest.CaptureFixture[str], *words: str) -> tuple[int, str]:
    code = main(["session", *words])
    return code, capsys.readouterr().out


def _seed_page(store: Store) -> None:
    seed_programs(store)
    tick(store, ONE, now=_now())
    report(store, "Merge now?", conversation="talk", now=_now())
    say(store, "talk", "design the next one", now=_now())
    ask(store, "run-1")
    report_runs(store, open_run("run-1", HERE), open_run("elsewhere", "/work/other"))


def test_both_machines_get_the_document_the_operation_gives(tmp_path: Path) -> None:
    with two_machine_hub(tmp_path) as hub:
        in_process = _seeded_document(hub)

        own = hub.clients[FIRST].run("session", ONE, "-j")
        other = hub.clients[SECOND].run("session", ONE, "-j")

    assert (own.code, other.code) == (EXIT_OK, EXIT_OK), (own.err, other.err)
    assert own.json == other.json == in_process
    # On the session's own machine too, the runs are those of its stored report.
    assert [run["run_id"] for run in json.loads(own.out)["runs"]] == ["run-1"]


def _seeded_document(hub: FixtureHub) -> object:
    hub.stop()
    with hub.seeded_store(FIRST) as store:
        _seed_page(store)
        shown = page(store, now=_now())
    hub.start()
    return json.loads(json.dumps(result_document(shown)))


def test_a_running_session_prints_every_part(
    store: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    tick(store, ONE, now=_now())
    report(store, "Reading the plan", conversation="talk", now=_now())
    waiting = SessionState.WAITING
    report(store, "Merge now?", conversation="talk", state=waiting, now=_now())
    say(store, "talk", "design the next one", now=_now())
    ask(store, "run-1")
    ask(store, "run-2", state=QuestionState.CLOSED)
    report_runs(store, open_run("run-1", HERE))

    code, out = _run(capsys, ONE)

    assert code == EXIT_OK
    lines = out.splitlines()
    assert lines[0] == QUOTED_DATA_NOTICE
    assert SAID_NOTICE in lines
    assert f"{NAMES[CORE]} · waiting on you <1m" in lines
    assert "  Merge now?" in lines
    assert f"claude-code · local · {HERE} · up 1h 0m · trading · 9.9.9" in lines
    assert any("Reading the plan" in line and "hook" in line for line in lines)
    assert any("design the next one" in line for line in lines)
    assert "  waiting on you · run-1" in lines
    (answer,) = [line for line in lines if "amoeba answer" in line]
    assert "amoeba answer run-1 --paused-at" in answer
    assert "  closed · run-2" in lines
    assert any(line.startswith("Runs, as local reported ") for line in lines)
    assert OLDER_NOT_SHOWN not in out


def test_an_ended_session_prints_when_it_last_reported(
    store: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    tick(store, ONE, beat_ago=SLEPT, now=_now())
    report(store, "Before the sleep", times=SESSION_LIST_LIMIT + 1, now=_now())

    code, out = _run(capsys, ONE)

    assert code == EXIT_OK
    assert NOT_RUNNING in out
    assert "last reported " in out
    assert "Before the sleep" in out
    assert f"  {OLDER_NOT_SHOWN}" in out.splitlines()
    assert "From this checkout" not in out


def test_the_users_messages_are_printed_whole(
    store: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    tick(store, ONE, now=_now())
    without = _run(capsys, ONE)[1]
    _write(store, "word " * 100, MARKUP)

    out = _run(capsys, ONE)[1]

    assert YOUR_MESSAGES not in without
    assert out.count("word") >= 100
    lines = out.splitlines()
    assert YOUR_MESSAGES in lines
    assert f"    {QUESTION_LABEL}" in lines
    assert f"      {MARKUP}" in lines
    assert OLDER_NOT_SHOWN not in out


def test_an_ended_session_that_never_reported_prints_its_messages(
    store: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    _write(store, "Friday", None)

    code, out = _run(capsys, ONE)

    assert code == EXIT_OK
    assert f"{NAMES[CORE]} · local · {NEVER_REPORTED}" in out.splitlines()
    assert "      Friday" in out.splitlines()
    assert "undelivered" in out


def _write(store: Store, text: str, question: str | None) -> None:
    """A message of the user's to ``ONE``."""
    with store.write() as transaction:
        write_message(
            transaction,
            text,
            session_id=ONE,
            member_id=CORE,
            question=question,
            now=_now(),
        )


def test_a_session_with_only_the_tools_reports_says_why_it_has_no_words(
    store: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    tick(store, ONE, now=_now())
    report(store, "From the agent", now=_now())

    without_hooks = _run(capsys, ONE)[1]
    report(store, "From a hook", conversation="talk", now=_now())
    with_hooks = _run(capsys, ONE)[1]

    assert "From the agent" in without_hooks
    assert NO_WORDS in without_hooks and NO_HOOKS in without_hooks
    assert NO_WORDS in with_hooks and NO_HOOKS not in with_hooks


def test_a_machine_with_no_runs_report_says_how_to_make_one(
    store: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    tick(store, ONE, now=_now())

    out = _run(capsys, ONE)[1]

    expected = "  local has not reported its runs. `amoeba status` there reports them."
    assert expected in out.splitlines()


def test_a_runs_report_that_cannot_be_read_prints_why(
    store: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    tick(store, ONE, now=_now())
    put_runs_text(store, "{")

    assert "  unreadable: document: " in _run(capsys, ONE)[1]


def test_markup_is_printed_as_text(
    store: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    tick(store, ONE, now=_now())
    report(store, MARKUP, conversation="talk", now=_now())
    say(store, "talk", MARKUP, now=_now())
    ask(store, MARKUP)

    assert _run(capsys, ONE)[1].count(MARKUP) >= 4


@pytest.mark.parametrize(
    ("asked", "code"),
    [
        ("f" * 32, "no_such_session"),
        (ONE[:8], "ambiguous_session"),
        (ONE[:7], "malformed"),
    ],
)
def test_a_refusal_exits_one_naming_its_code(
    store: Store, capsys: pytest.CaptureFixture[str], asked: str, code: str
) -> None:
    tick(store, ONE, now=_now())
    tick(store, ONES_TWIN, now=_now())

    exit_code, out = _run(capsys, asked)

    assert exit_code == EXIT_REJECTED
    assert out.startswith(f"rejected: {code}: ")
