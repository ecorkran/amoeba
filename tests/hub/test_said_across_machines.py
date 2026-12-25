"""The record of the user's words through a real hub, from two machines (slice 271):
the calling machine's name, the sweep on any call, what a refusal holds, and ``said``
read on the other machine."""

from __future__ import annotations

import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from cf_fixtures import (
    DEFAULT_WORKTREE,
    OUTSIDE_ANY_PROJECT,
    fake_cf_run,
    write_fake_cf,
)
from cli.record_said_support import SESSION, FakeClock, failures
from hub_fixture import FIRST, SECOND, ClientHome, FixtureHub, two_machine_hub
from transcript_entries import pm_prompt, write_transcript

from amoeba.cli.exit_codes import EXIT_OK
from amoeba.cli.main import main
from amoeba.cli.record_said_command import run_record_said
from amoeba.client.call import call
from amoeba.client.client_file import load_client_file
from amoeba.client.errors import HubRefusedError
from amoeba.hub import calls
from amoeba.operations.here import gather_caller
from amoeba.operations.here_document import HereCaller
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS
from amoeba.store.said import NewSaid, record_said
from amoeba.store.store import Store
from amoeba.wiring_door import join
from hub.in_process_hub import InProcessHub
from hub.join_support import code_reader

MARKER = "XQZMARKERXQZ"


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[FixtureHub]:
    with two_machine_hub(tmp_path) as running:
        yield running


def _call(
    hub: FixtureHub, machine: str, name: str, document: object
) -> dict[str, object]:
    home = hub.clients[machine].home
    cert = home / "pinned-hub-cert.pem"
    client = load_client_file(home / "client.yaml", cert)
    return call(client, cert, name, document)


def _said_document(text: str = "merge it now") -> dict[str, Any]:
    return {
        "session_id": "session-1",
        "here": {"not_a_project": "no project here"},
        "directory": "/work",
        "entry": {
            "entry_uuid": "entry-1",
            "text": text,
            "text_cut": False,
            "question": None,
            "question_cut": False,
        },
    }


def _rows(hub: FixtureHub) -> list[tuple[str, str]]:
    """Every row's machine and entry, on a plain connection, which sweeps nothing."""
    with closing(sqlite3.connect(hub.layout.store_path)) as connection:
        return list(connection.execute("SELECT machine, entry_uuid FROM said_records"))


def test_a_record_through_the_door_has_the_calling_machines_name(
    hub: FixtureHub,
) -> None:
    _call(hub, SECOND, "said_record", _said_document())

    assert _rows(hub) == [(SECOND, "entry-1")]


def test_a_row_past_its_time_is_gone_after_another_machines_tick(
    hub: FixtureHub,
) -> None:
    def expired(store: Store) -> None:
        past = datetime.now(UTC) - timedelta(days=1)
        new = NewSaid(
            session_id="session-1",
            entry_uuid="old-entry",
            project_id=None,
            directory="/work",
            text="old words",
            text_cut=False,
            question=None,
            question_cut=False,
        )
        with store.write() as transaction:
            record_said(transaction, new, now=past, expires_at=past)

    hub.stop()
    hub.seed(expired, acting_as=FIRST)
    hub.start()
    assert _rows(hub) == [(FIRST, "old-entry")]

    _call(
        hub,
        SECOND,
        "session_tick",
        {
            "here": {"not_a_project": "no project here"},
            "session_id": "b" * 32,
            "client": "claude-code",
            "directory": "/work",
            "client_version": "1.2.3",
            "last_seen": None,
            "push_confirmed": False,
            "client_process": None,
        },
    )

    assert _rows(hub) == []


def test_a_refused_documents_words_are_in_neither_the_log_nor_the_error(
    hub: FixtureHub,
) -> None:
    over = (MARKER * (SAID_TEXT_MAX_CHARS // len(MARKER) + 1))[
        : SAID_TEXT_MAX_CHARS + 1
    ]

    with pytest.raises(HubRefusedError) as error:
        _call(hub, FIRST, "said_record", _said_document(over))

    assert "said_record" in str(error.value)
    assert MARKER not in str(error.value)
    assert MARKER not in hub.layout.hub_log.read_text(encoding="utf-8")
    assert _rows(hub) == []


def _record_said(tmp_path: Path, clock: FakeClock, entry_uuid: str) -> None:
    """The child of ``record-said`` for one message typed at ``clock``'s time."""
    transcript = write_transcript(
        tmp_path / "session.jsonl",
        pm_prompt("merge it now", entry_uuid, clock.now),
    )
    code = run_record_said(
        SESSION,
        str(transcript),
        str(tmp_path),
        cf_run=fake_cf_run(OUTSIDE_ANY_PROJECT),
        waiting=clock.waiting(),
    )
    assert code == 0


def test_a_stopped_hub_costs_that_message_one_line_and_the_next_is_recorded(
    hub: FixtureHub, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("AMOEBA_HOME", str(hub.clients[FIRST].home))
    hub.stop()

    _record_said(tmp_path, FakeClock(), "entry-1")

    [line] = failures()
    assert "HubUnreachableError" in line["reason"]
    assert hub.address in line["reason"]
    hub.start()
    _record_said(
        tmp_path, FakeClock(now=datetime.now(UTC) + timedelta(minutes=1)), "entry-2"
    )
    assert _rows(hub) == [(FIRST, "entry-2")]
    assert len(failures()) == 1


def test_a_hub_that_does_not_serve_the_step_costs_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    older = tuple(name for name in calls.STEP_CALLS if name != "said_record")
    monkeypatch.setattr(calls, "STEP_CALLS", older)
    with InProcessHub(tmp_path / "hub") as serving:
        join(
            serving.address,
            "alpha",
            code_reader(serving, "alpha"),
            set_aside_local=False,
        )

        _record_said(tmp_path, FakeClock(), "entry-1")

    [line] = failures()
    assert "HubRefusedError" in line["reason"]
    assert "said_record" in line["reason"]


def _record_from(
    hub: FixtureHub, machine: str, entry_uuid: str, project_id: str
) -> int:
    document = _said_document(f"words of {entry_uuid}")
    document["here"] = {"project_id": project_id}
    document["directory"] = f"/work/{machine}"
    document["entry"]["entry_uuid"] = entry_uuid
    document["entry"]["question"] = f"the question before {entry_uuid}?"
    number = _call(hub, machine, "said_record", document)["number"]
    assert isinstance(number, int)
    return number


def test_a_message_from_one_machine_is_shown_on_the_other_by_number(
    hub: FixtureHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    number = _record_from(hub, FIRST, "entry-1", "a-project")
    monkeypatch.setenv("AMOEBA_HOME", str(hub.clients[SECOND].home))

    assert main(["said", str(number)]) == EXIT_OK

    out = capsys.readouterr().out
    assert f"   {FIRST}   a-project   /work/{FIRST}\n" in out
    assert "  the question before entry-1?\n" in out
    assert "  words of entry-1\n" in out


def test_the_bare_list_is_the_calling_machines_for_the_callers_project(
    hub: FixtureHub,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    here = gather_caller(tmp_path, fake_cf_run(DEFAULT_WORKTREE))
    assert isinstance(here, HereCaller)
    _record_from(hub, FIRST, "entry-first", here.project_id)
    _record_from(hub, SECOND, "entry-here", here.project_id)
    _record_from(hub, SECOND, "entry-elsewhere", "another-project")
    write_fake_cf(tmp_path / "bin", DEFAULT_WORKTREE)
    path = f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}"
    monkeypatch.setenv("PATH", path)
    monkeypatch.setenv("AMOEBA_HOME", str(hub.clients[SECOND].home))

    assert main(["said"]) == EXIT_OK

    out = capsys.readouterr().out
    assert "words of entry-here" in out
    assert "entry-first" not in out
    assert "entry-elsewhere" not in out


def _run(client: ClientHome, where: Path, *args: str) -> str:
    done = client.run_in(where, *args)
    assert done.code == 0, done.err + done.out
    return done.out


def test_a_request_sent_with_said_shows_the_words_in_the_other_machines_inbox(
    hub: FixtureHub,
) -> None:
    alpha, beta = hub.clients[FIRST], hub.clients[SECOND]
    sender = alpha.clone("sender", "https://github.com/org/sender", "cf-sender")
    asked = beta.clone("asked", "https://github.com/org/asked", "cf-asked", "asked")
    _run(alpha, sender, "add")
    _run(beta, asked, "add")
    number = _record_from(hub, FIRST, "entry-1", "cf-sender")

    _run(
        alpha, sender, "send", "--id", "ask-1", "--to", "asked", "--subject", "s",
        "--body", "b", "--said", str(number),
    )  # fmt: skip

    (request,) = json.loads(_run(beta, asked, "inbox", "-j"))["requests"]
    assert request["said"]["state"] == "shown"
    assert request["said"]["record"]["text"] == "words of entry-1"
    assert request["said"]["record"]["machine"] == FIRST
    shown = _run(beta, asked, "inbox")
    assert f"from record {number} " in shown
    assert '"words of entry-1"' in shown
