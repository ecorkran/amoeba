"""The record of the user's words through a real hub, from two machines (slice 271):
the calling machine's name, the sweep on any call, and what a refusal holds."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from hub_fixture import FIRST, SECOND, FixtureHub, two_machine_hub

from amoeba.client.call import call
from amoeba.client.client_file import load_client_file
from amoeba.client.errors import HubRefusedError
from amoeba.operations.said_models import SAID_TEXT_MAX_CHARS
from amoeba.store.said import NewSaid, record_said
from amoeba.store.store import Store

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
