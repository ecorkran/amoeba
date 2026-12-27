"""``list sessions`` through the door (slice 380, D7): the same document as the
in-process read, and an older hub's rejection of the subject, named as the hub's."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

import pytest
from cf_fixtures import fake_cf_run
from store.decision_support import CORE, LINT, NAMES, TOOLS, TRADING

from amoeba import wiring
from amoeba.cli.main import main
from amoeba.config.home import StateLayout
from amoeba.operations import served_runners
from amoeba.operations.list_sessions import SessionsView, list_sessions
from amoeba.operations.list_view import ListOutcome, ListRequest, ListSubject
from amoeba.operations.names import Door, OperationName
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.served import result_document
from amoeba.operations.status_models import StatusOutcome, StatusResult
from amoeba.store.callers import ActingMachine
from amoeba.store.machines import the_owner
from amoeba.store.models import Session
from amoeba.store.sessions import upsert_session
from amoeba.wire.protocol import HUB_OLDER_MESSAGE, UPGRADE_THE_HUB
from amoeba.wire.times import DOOR_VERSION
from amoeba.wiring_door import join
from hub.call_support import NOW
from hub.in_process_hub import InProcessHub
from hub.join_support import client_layout, code_reader

SUBJECT_PROBLEM = "subject: Input should be 'programs', 'members' or 'standing'"


@pytest.fixture
def hub(tmp_path: Path) -> Iterator[InProcessHub]:
    with InProcessHub(tmp_path) as running:
        yield running


@pytest.fixture
def layout(hub: InProcessHub) -> StateLayout:
    join(hub.address, "alpha", code_reader(hub, "alpha"), set_aside_local=False)
    return client_layout()


def _seed_sessions(hub: InProcessHub) -> None:
    with hub.rig.open_store() as store:
        with store.read() as transaction:
            owner = the_owner(transaction)
            (machine_id,) = transaction.execute(
                "SELECT machine_id FROM machines WHERE name = 'alpha'"
            ).fetchone() or (None,)
        assert isinstance(machine_id, int)
        store.act_as(ActingMachine(machine_id, owner))
        with store.write() as transaction:
            for index, member in enumerate((CORE, LINT)):
                upsert_session(
                    transaction,
                    Session(
                        session_id=f"session-{member}",
                        member_id=member,
                        client="claude-code",
                        directory=f"/work/{member}",
                        started_at=NOW - timedelta(minutes=10 - index),
                        heartbeat_at=NOW,
                        push_confirmed_at=None,
                        client_version="9.9.9",
                        door_version=DOOR_VERSION,
                    ),
                )


def _in_process(hub: InProcessHub) -> SessionsView:
    with hub.rig.open_store() as store:
        return list_sessions(store, hub.rig.config(), hub.rig.clock, DOOR_VERSION)


def test_the_cli_gives_the_document_the_in_process_read_gives(
    hub: InProcessHub, layout: StateLayout, tmp_path: Path
) -> None:
    _seed_sessions(hub)

    listed = wiring.invoke(
        OperationName.LIST, {"subject": "sessions"}, tmp_path, Door.CLI
    )

    assert isinstance(listed, SessionsView)
    assert result_document(listed) == result_document(_in_process(hub))
    assert [(row.member_name, row.programs) for row in listed.sessions] == [
        (NAMES[CORE], (TRADING,)),
        (NAMES[LINT], (TOOLS,)),
    ]


def _as_an_older_hub(monkeypatch: pytest.MonkeyPatch) -> None:
    """Reject the later subjects as a hub of an earlier release does."""
    real = served_runners.list_view

    def older(*args: object, **kwargs: object) -> ListOutcome:
        asked = ListRequest.model_validate(args[2])
        if asked.subject in (ListSubject.SESSIONS, ListSubject.RULES):
            return StatusResult(
                outcome=StatusOutcome.REJECTED,
                rejection=RejectCode.MALFORMED,
                problems=(SUBJECT_PROBLEM,),
            )
        return real(*args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(served_runners, "list_view", older)


@pytest.mark.parametrize(
    "words", [["sessions"], ["rules"], ["rules", "--program", TRADING]]
)
def test_an_older_hubs_rejection_is_shown_with_the_line_naming_the_hub(
    words: list[str],
    hub: InProcessHub,
    layout: StateLayout,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _as_an_older_hub(monkeypatch)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("amoeba.operations.here.cf_run", fake_cf_run, raising=False)

    main(["list", *words])

    shown = capsys.readouterr()
    text = shown.out + shown.err
    assert SUBJECT_PROBLEM in text
    assert HUB_OLDER_MESSAGE in text
    assert text.index(SUBJECT_PROBLEM) < text.index(HUB_OLDER_MESSAGE)
    assert UPGRADE_THE_HUB in HUB_OLDER_MESSAGE
