"""The ``-j`` documents of ``status`` and ``list`` as slice 269 found them.

:func:`capture` builds one fixed store (fixed ids, a fixed clock, sessions and
machines at ``DOOR_VERSION``), runs each operation in process through
``wiring_gather.place_served`` and returns each result as the CLI prints it. The runs
come from an in-process listing and ``FakeCf``, never from a subprocess. Directories
are relative to the capture's root, so no temporary path reaches a document.

``uv run python tests/readable_baseline.py`` writes ``tests/fixtures/before_269``.
That was done before slice 269's first source change, and again in slice 267, which
changes the documents (``programs`` for a member's ``program``, a dependency's
``program``). Run it again only to change what the baseline covers, from source that
predates the change being checked, or for a slice that changes the documents.
"""

from __future__ import annotations

import contextlib
import json
import tempfile
from collections.abc import Mapping
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Final

from hub.call_support import machine_with_token
from operations.status_support import CfAnswer, FakeCf, status_deps
from store.seed import insert_checkout, insert_member, insert_pair, insert_program
from store_open import open_local_store
from user_configs import user_config

from amoeba.cli.commands import JSON_INDENT
from amoeba.operations.deps import Deps
from amoeba.operations.names import OperationName
from amoeba.operations.reject_codes import RejectCode
from amoeba.operations.runs_document import (
    LookupKind,
    OpenRun,
    RunCheckpoint,
    RunLookup,
    RunsDocument,
)
from amoeba.store.machine_runs import put_machine_runs
from amoeba.store.machines import (
    act_as_local,
    hash_token,
    machine_for_token,
    touch_machine,
)
from amoeba.store.message_rejections import record_rejection
from amoeba.store.messages import insert_request
from amoeba.store.models import Session
from amoeba.store.sessions import upsert_session
from amoeba.store.standing import give_standing, withdraw_standing
from amoeba.store.store import Store
from amoeba.store.vocabulary import ConsumedMode, Door, RulesFrom, StandingReach
from amoeba.upstream.squadron.run_list import ListedCheckpoint, ListedRun
from amoeba.wire.times import DOOR_VERSION
from amoeba.wiring_gather import place_served
from amoeba.wiring_results import result_document

#: Stands in a document for the directory it was captured in, a new one each time.
SHOWN_ROOT: Final = "/captured"
BASELINE_DIR: Final = Path(__file__).parent / "fixtures" / "before_269"
#: Each captured call: the fixture's file name, the operation and its request.
BASELINE_CALLS: Final[Mapping[str, tuple[OperationName, dict[str, object]]]] = {
    "status": (OperationName.STATUS, {}),
    "list-members": (OperationName.LIST, {"subject": "members"}),
    "list-programs": (OperationName.LIST, {"subject": "programs"}),
    "list-programs-all": (OperationName.LIST, {"subject": "programs", "all": True}),
    "list-dependencies": (OperationName.LIST, {"subject": "dependencies"}),
    "list-standing": (OperationName.LIST, {"subject": "standing"}),
    "list-standing-all": (OperationName.LIST, {"subject": "standing", "all": True}),
    "list-rejected": (OperationName.LIST, {"program": "nope"}),
}

NOW: Final = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)
CLIENT_VERSION: Final = "0.2.14"
_OTHER_MACHINE: Final = "beta"
_OTHER_TOKEN: Final = "baseline-beta-token"

# The directory the calls are made from: in no project, so every program is in scope.
_CALLER_DIR: Final = Path("work/elsewhere")
_DATA_DIR: Final = Path("work/data")
_BROKEN_DIR: Final = Path("work/broken")
_MISSING_DIR: Final = Path("work/missing")


def render_document(document: object) -> str:
    """A ``-j`` document as the CLI prints it."""
    return json.dumps(document, indent=JSON_INDENT, ensure_ascii=False) + "\n"


def _ago(**span: float) -> datetime:
    return NOW - timedelta(**span)


def _seed_registry(store: Store) -> None:
    """Programs ``trading`` (two members, a concept, a pair) and ``tools`` (one)."""
    with store.write() as transaction:
        for program, concept in (
            ("trading", ("data", "project-documents/user/000-concept.trading.md")),
            ("tools", (None, None)),
        ):
            insert_program(
                transaction,
                program_id=program,
                concept_member=concept[0],
                concept_path=concept[1],
                registered_at=_ago(days=3),
                updated_at=_ago(days=3),
            )
        for member, program, name, rules_from, rules in (
            ("data", "trading", "trading-data", RulesFrom.CONFIG_DEFAULT, ()),
            ("ui", "trading", "trading-ui", RulesFrom.NAMED, ("RULES.md",)),
            ("lint", "tools", None, RulesFrom.NAMED, ()),
        ):
            insert_member(
                transaction,
                project_id=member,
                program_id=program,
                rules_paths=rules,
                authorize_allow=(),
                authorize_deny=(),
                registered_at=_ago(days=3),
                updated_at=_ago(days=3),
                rules_from=rules_from,
                name=name,
                origin=None if name is None else f"github.com/fixture/{name}",
            )
        for member in ("data", "ui", "lint"):
            insert_checkout(
                transaction,
                member_id=member,
                cf_project_id=member,
                path=f"/home/fixture/{member}",
                wake_command="wake-data" if member == "data" else None,
                now=_ago(days=3),
            )
        insert_pair(
            transaction,
            program_id="trading",
            provider_id="data",
            consumer_id="ui",
            consumed=ConsumedMode.FROM_SOURCE,
            registered_at=_ago(days=2),
            updated_at=_ago(days=2),
        )


def _seed_records(store: Store) -> None:
    """Two standing answers (one withdrawn), an open request and a rejected call."""
    with store.write() as transaction:
        give_standing(
            transaction,
            "Keep the public API as it is.",
            StandingReach.ALL,
            None,
            None,
            _ago(days=2),
        )
        withdrawn, _new = give_standing(
            transaction,
            "Prefer SQLite for local state.",
            StandingReach.PROGRAM,
            "trading",
            None,
            _ago(days=2),
        )
        withdraw_standing(transaction, withdrawn, "superseded", _ago(days=1))
        insert_request(
            transaction,
            message_id="request-0001",
            from_member="ui",
            to_member="data",
            parent_id=None,
            parent_depth=None,
            subject="Add the settled price column to the daily bars export",
            body="The chart needs it.",
            ttl=timedelta(days=30),
            now=_ago(hours=5),
        )
        record_rejection(
            transaction,
            "ui",
            OperationName.SEND.value,
            "nobody",
            None,
            None,
            RejectCode.MALFORMED.value,
            "no member is named nobody",
            _ago(hours=4),
        )


def _session(session_id: str, member: str, *, confirmed: bool) -> Session:
    return Session(
        session_id=session_id,
        member_id=member,
        client="claude-code",
        directory=f"/home/fixture/{member}",
        started_at=_ago(hours=2),
        heartbeat_at=_ago(seconds=5),
        push_confirmed_at=_ago(minutes=30) if confirmed else None,
        client_version=CLIENT_VERSION,
        door_version=DOOR_VERSION,
    )


def _other_machine_runs() -> RunsDocument:
    return RunsDocument(
        open_runs=(
            OpenRun(
                run_id="run-beta-1",
                pipeline="p6-implement",
                status="paused",
                working_directory="/home/beta/lint",
                checkpoint=RunCheckpoint(
                    kind="gate",
                    paused_at="2026-11-30T09:00:00Z",
                    question="Ship?",
                ),
                lookup=RunLookup(kind=LookupKind.PROJECT, project_id="lint"),
            ),
        )
    )


def _seed_machines(store: Store) -> None:
    """The local machine's session, and machine ``beta`` with a session and a report."""
    with store.write() as transaction:
        upsert_session(transaction, _session("session-local", "data", confirmed=True))
        token_hash = hash_token(_OTHER_TOKEN)
        machine_with_token(transaction, _OTHER_MACHINE, token_hash, _ago(days=2))
        touch_machine(
            transaction, token_hash, _ago(minutes=3), CLIENT_VERSION, DOOR_VERSION
        )
        beta = machine_for_token(transaction, token_hash)
    assert beta is not None
    store.act_as(beta)
    with store.write() as transaction:
        insert_checkout(
            transaction,
            member_id="lint",
            cf_project_id="lint",
            path="/home/beta/lint",
            now=_ago(days=2),
        )
        upsert_session(transaction, _session("session-beta", "lint", confirmed=False))
        put_machine_runs(
            transaction, _other_machine_runs().model_dump_json(), _ago(minutes=3)
        )
    act_as_local(store)


def _listing() -> list[ListedRun]:
    """A run under ``data``, one finished, and a paused run for each unplaced reason."""
    gate = ListedCheckpoint(
        kind="gate", paused_at="2026-11-30T08:00:00Z", question="Go on?"
    )
    return [
        ListedRun("run-active", "p6-implement", "in_progress", _DATA_DIR, None),
        ListedRun("run-done", "p6-implement", "completed", _DATA_DIR, None),
        ListedRun("run-nowhere", "p4-slice", "paused", None, gate),
        ListedRun("run-gone", "p4-slice", "paused", _MISSING_DIR, gate),
        ListedRun("run-broken", "p5-tasks", "paused", _BROKEN_DIR, None),
    ]


def baseline_deps(root: Path) -> Deps:
    """The fixed clock, the listing and ``FakeCf``; directories are made under
    ``root``, which the caller makes current."""
    for directory in (_CALLER_DIR, _DATA_DIR, _BROKEN_DIR):
        (root / directory).mkdir(parents=True, exist_ok=True)
    cf = FakeCf(
        {
            _CALLER_DIR: CfAnswer.NOT_A_PROJECT,
            _DATA_DIR: "data",
            _BROKEN_DIR: CfAnswer.FAILS,
        }
    )
    base = status_deps(root, cf=cf, runs=_listing())
    return replace(base, clock=lambda: NOW)


def capture(root: Path) -> dict[str, str]:
    """Each :data:`BASELINE_CALLS` result, printed, on a fresh store under ``root``."""
    root.mkdir(parents=True, exist_ok=True)
    printed: dict[str, str] = {}
    with contextlib.chdir(root), open_local_store(root / "amoeba.sqlite3") as store:
        _seed_registry(store)
        _seed_records(store)
        _seed_machines(store)
        deps = baseline_deps(root)
        for name, (operation, request) in BASELINE_CALLS.items():
            result = place_served(
                operation, store, request, _CALLER_DIR, Door.CLI, deps, user_config
            )
            document = render_document(result_document(result))
            printed[name] = document.replace(str(root), SHOWN_ROOT)
    return printed


def _write_baseline() -> None:
    BASELINE_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as root:
        for name, text in capture(Path(root)).items():
            (BASELINE_DIR / f"{name}.json").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    _write_baseline()
