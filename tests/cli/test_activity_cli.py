"""``amoeba activity`` (slice 384): the document from every machine, each flag, and its
codes."""

from __future__ import annotations

import json
import shlex
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from hub.in_process_hub import InProcessHub
from hub.join_support import code_reader
from hub_fixture import FIRST, SECOND, two_machine_hub
from store.activity_recent import MARKUP, NOTES, seed_recent
from store.decision_support import CORE, LINT, NAMES, TOOLS
from store.user_message_support import STALE_SECONDS

from amoeba.cli.exit_codes import EXIT_ERROR, EXIT_OK, EXIT_REJECTED
from amoeba.cli.main import main
from amoeba.cli.render.activity import BEFORE_FLAG, NOTHING_TO_LIST
from amoeba.config.home import state_layout
from amoeba.hub import calls
from amoeba.operations.activity import ACTIVITY_PAGE_SIZE, activity
from amoeba.operations.activity_models import ActivityResult
from amoeba.operations.local_store import open_state_store
from amoeba.store.store import Store
from amoeba.wire.protocol import SERVED_OPERATIONS
from amoeba.wiring_door import join
from amoeba.wiring_results import result_document
from cli.cli_support import write_config

#: The lines ``seed_recent`` writes beside its notes, with a page of 50.
NEWEST = ("said:1", "report:1", "release:1", "standing:1")


@pytest.fixture
def seeded() -> Iterator[Store]:
    """This machine's own store, with a config; each command opens it again."""
    write_config()
    with open_state_store(state_layout()) as opened:
        seed_recent(opened)
        yield opened


def _run(capsys: pytest.CaptureFixture[str], *words: str) -> tuple[int, str]:
    code = main(["activity", *words])
    return code, capsys.readouterr().out


def _listed(capsys: pytest.CaptureFixture[str], *words: str) -> dict[str, Any]:
    code, out = _run(capsys, *words, "-j")
    assert code == EXIT_OK, out
    return json.loads(out)


def _records(document: dict[str, Any]) -> list[str]:
    return [f"{line['kind']}:{line['id']}" for line in document["lines"]]


def test_both_machines_get_the_document_the_operation_gives(tmp_path: Path) -> None:
    documents: list[dict[str, object]] = [{}, {"unread": True}, {"record": "said:1"}]
    with two_machine_hub(tmp_path) as hub:
        hub.stop()
        with hub.seeded_store(FIRST) as store:
            seed_recent(store)
            expected = [
                json.loads(json.dumps(result_document(_activity(store, each))))
                for each in documents
            ]
        hub.start()

        beta = hub.clients[SECOND]
        got = [
            beta.run("activity", "-j"),
            beta.run("activity", "--unread", "-j"),
            beta.run("activity", "said:1", "-j"),
        ]
        alpha = hub.clients[FIRST].run("activity", "-j")
        by_machine = beta.run("activity", "--machine", FIRST, "-j")

    assert [each.code for each in got] == [EXIT_OK] * 3, got
    assert [each.json for each in got] == expected
    assert alpha.json == expected[0]
    assert _records(json.loads(by_machine.out)) == ["said:1", "report:1"]


def _activity(store: Store, document: dict[str, object]) -> ActivityResult:
    return activity(store, document, _now, stale_seconds=STALE_SECONDS)


def _now() -> datetime:
    return datetime.now(UTC)


def test_each_filter_flag_narrows_the_list(
    seeded: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    whole = _listed(capsys)
    assert _records(whole)[: len(NEWEST)] == list(NEWEST)

    assert _records(_listed(capsys, "--kind", "release")) == ["release:1"]
    of_lint = _listed(capsys, "--member", NAMES[LINT], "--kind", "amoeba_answer")
    assert _records(of_lint) == ["amoeba_answer:1"]
    of_core = _listed(capsys, "--member", CORE, "--kind", "amoeba_answer")
    assert _records(of_core) == []
    of_tools = _listed(capsys, "--program", TOOLS, "--kind", "standing")
    assert _records(of_tools) == ["standing:1"]
    assert _records(_listed(capsys, "--machine", "local")) == ["said:1", "report:1"]


def test_unread_gives_the_answers_and_what_marks_them_read(
    seeded: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    unread = _listed(capsys, "--unread")
    assert _records(unread) == ["pm_answer:2", "amoeba_answer:1"]
    assert (unread["unread_count"], unread["read_through"]) == (2, 2)

    text = _run(capsys, "--unread")[1]
    command = next(line for line in text.splitlines() if "mark-read" in line)
    assert main(shlex.split(command)[1:]) == EXIT_OK
    capsys.readouterr()

    after = _run(capsys, "--unread")[1]
    assert (
        "0 answers and cases are not marked read (marker at 2, cases marker at 0)"
        in after
    )
    assert NOTHING_TO_LIST in after


def test_the_printed_position_goes_on_from_there(
    seeded: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    first = _listed(capsys)
    text = _run(capsys)[1]
    flags = next(line for line in text.splitlines() if BEFORE_FLAG in line)
    assert shlex.split(flags) == [BEFORE_FLAG, first["next"]]

    second = _listed(capsys, *shlex.split(flags))

    assert len(first["lines"]) == ACTIVITY_PAGE_SIZE
    both = _records(first) + _records(second)
    assert second["next"] is None
    assert sum(record.startswith("note:") for record in set(both)) == NOTES
    # The request sent is the oldest line, and its record's end the only repeat.
    assert both[-1] == "request:ask-1"
    assert "--before" not in _run(capsys, *shlex.split(flags))[1]


def test_a_record_is_printed_whole(
    seeded: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = _run(capsys, "request:ask-1")

    assert code == EXIT_OK
    assert f"request:ask-1 · {NAMES[CORE]}" in out
    assert "  body: body of ask-1" in out.splitlines()
    assert "  result: result of ask-1" in out.splitlines()


def test_no_control_character_of_a_text_reaches_the_terminal(
    seeded: Store, capsys: pytest.CaptureFixture[str]
) -> None:
    shown = MARKUP.replace("\x1b", "\\x1b").replace("\x07", "\\x07")

    for words in ((), ("--kind", "request"), ("request:ask-1",), ("said:1",)):
        out = _run(capsys, *words)[1]
        assert shown in out, words
        assert "\x1b" not in out and "\x07" not in out


@pytest.mark.parametrize(
    ("words", "code"),
    [
        (("--program", "nowhere"), "unknown_program"),
        (("--member", "nobody"), "unknown_member"),
        (("--machine", "nothing"), "unknown_machine"),
        (("note:ask-1",), "no_such_record"),
        (("--kind", "everything"), "malformed"),
        (("--before", "yesterday"), "malformed"),
        (("--unread", "--machine", "local"), "malformed"),
        (("said:1", "--kind", "said"), "malformed"),
    ],
)
def test_a_refusal_exits_one_naming_its_code(
    seeded: Store, capsys: pytest.CaptureFixture[str], words: tuple[str, ...], code: str
) -> None:
    exit_code, out = _run(capsys, *words)

    assert exit_code == EXIT_REJECTED
    assert out.startswith(f"rejected: {code}: ")


@contextmanager
def _hub_from_before(
    root: Path, monkeypatch: pytest.MonkeyPatch
) -> Generator[InProcessHub]:
    """A hub that has no ``activity``, as every earlier release's."""
    served = tuple(name for name in SERVED_OPERATIONS if name != "activity")
    monkeypatch.setattr(calls, "SERVED_OPERATIONS", served)
    with InProcessHub(root) as running:
        yield running


def test_a_hub_that_does_not_serve_it_is_said_to_be_the_one(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with _hub_from_before(tmp_path, monkeypatch) as hub:
        read_code = code_reader(hub, "alpha")
        join(hub.address, "alpha", read_code, set_aside_local=False)

        code = main(["activity"])

    printed = capsys.readouterr()
    assert code == EXIT_ERROR
    assert "the door does not serve 'activity'" in printed.err
    assert printed.out == ""
