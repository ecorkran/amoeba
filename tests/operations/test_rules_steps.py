"""``rules_to_read`` and ``machine_rules`` (slice 385, D3, D5)."""

from __future__ import annotations

import subprocess
from collections.abc import Iterator
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from hub.call_support import ALPHA_TOKEN, HubRig, build_rig, result_of
from store.question_support import MEMBER_ID, NOW, OTHER_MEMBER_ID
from store.seed import insert_checkout, insert_member
from user_configs import user_config

from amoeba.operations.rules_document import (
    RULES_DOCUMENT_MAX_BYTES,
    TOO_LARGE_REASON,
    CheckoutRules,
    RulesCheckout,
    RulesDocument,
    RulesFile,
    parse_stored_rules,
)
from amoeba.operations.steps.dispatch import StepEdges
from amoeba.operations.steps.models import MACHINE_RULES, RULES_TO_READ
from amoeba.operations.steps.models_rules import (
    MachineRulesOutcome,
    MachineRulesRequest,
    RulesToReadReply,
    RulesToReadRequest,
)
from amoeba.operations.store_steps import LocalSteps
from amoeba.store.checkouts import delete_checkouts_of_member
from amoeba.store.machine_rules import (
    MachineRules,
    all_machine_rules,
    rules_claim_of,
)
from amoeba.store.machine_runs import claim_report
from amoeba.store.programs import remove_member
from amoeba.store.vocabulary import RulesFrom
from amoeba.wire.protocol import DoneReply, RefusalCode, RefusedReply
from operations.rules_gather_support import gathered
from operations.work_support import Rig, open_rig, seed_as

STORED = MachineRulesOutcome.STORED
SUPERSEDED = MachineRulesOutcome.SUPERSEDED
INTERVAL = timedelta(seconds=180)
#: A claim older than this may be replaced: the rig's reports are held off.
DUE = INTERVAL.total_seconds()
CHANGED = "2026-12-12T10:00:00+01:00"


@pytest.fixture
def rig(tmp_path: Path) -> Iterator[Rig]:
    opened = open_rig(tmp_path / "amoeba.sqlite3")
    with opened.store.write() as transaction:
        transaction.execute("UPDATE machines SET report_claimed_at = NULL")
    yield opened
    opened.store.close()


def _member(rig: Rig, project_id: str, rules: RulesFrom, *entries: str) -> None:
    with rig.store.write() as transaction:
        insert_member(
            transaction,
            project_id=project_id,
            program_id="demo",
            rules_paths=entries,
            authorize_allow=(),
            authorize_deny=(),
            registered_at=NOW,
            updated_at=NOW,
            rules_from=rules,
        )


def _checkout(rig: Rig, member_id: str, path: str) -> None:
    with rig.store.write() as transaction:
        insert_checkout(
            transaction,
            member_id=member_id,
            cf_project_id=f"cf{path.replace('/', '-')}",
            path=path,
            now=NOW,
        )


def _to_read(rig: Rig, **config: Any) -> RulesToReadReply:
    edges = StepEdges(lambda: rig.now, lambda: user_config().model_copy(update=config))
    return LocalSteps(rig.store, edges).run(RULES_TO_READ, RulesToReadRequest())


def _document(path: str = "CLAUDE.md") -> RulesDocument:
    listed = RulesFile(path=path, chars=10, changed_at=CHANGED)
    return RulesDocument(
        checkouts=(
            CheckoutRules(checkout_id=1, target="main", commit="c1", files=(listed,)),
        )
    )


def _claim(rig: Rig, claim_id: str) -> None:
    with rig.store.write() as transaction:
        assert claim_report(transaction, rig.local.machine_id, claim_id, rig.now, DUE)


def _send(rig: Rig, claim_id: str, document: RulesDocument) -> MachineRulesOutcome:
    request = MachineRulesRequest(claim_id=claim_id, checkouts=document.checkouts)
    return rig.steps().run(MACHINE_RULES, request).outcome


def _stored(rig: Rig) -> tuple[MachineRules, ...]:
    with rig.store.read() as transaction:
        return all_machine_rules(transaction)


# --- rules_to_read ----------------------------------------------------------------


def test_a_member_on_the_default_entries_follows_the_config(rig: Rig) -> None:
    _member(rig, "on-default", RulesFrom.CONFIG_DEFAULT)
    _checkout(rig, "on-default", "/work/default")

    (before,) = _to_read(rig, default_rules_paths=("CLAUDE.md",)).checkouts
    (after,) = _to_read(rig, default_rules_paths=("AGENTS.md", "X.md")).checkouts

    assert before == RulesCheckout(
        checkout_id=before.checkout_id,
        path="/work/default",
        cf_project_id="cf-work-default",
        entries=("CLAUDE.md",),
        optional=True,
    )
    assert (after.entries, after.optional) == (("AGENTS.md", "X.md"), True)


def test_a_members_own_entries_are_not_optional_and_none_is_none(rig: Rig) -> None:
    _member(rig, "own", RulesFrom.NAMED, "RULES.md", "rules/*.md")
    _checkout(rig, "own", "/work/own")
    _checkout(rig, MEMBER_ID, "/work/none")

    reply = _to_read(rig, passages_max_chars=1234)

    assert reply.passages_max_chars == 1234
    assert [(item.path, item.entries, item.optional) for item in reply.checkouts] == [
        ("/work/own", ("RULES.md", "rules/*.md"), False),
        ("/work/none", (), False),
    ]


def test_only_this_machines_checkouts_of_active_members_are_asked_for(
    rig: Rig,
) -> None:
    _checkout(rig, MEMBER_ID, "/work/a")
    _checkout(rig, OTHER_MEMBER_ID, "/work/b")
    seed_as(rig, rig.beta, lambda: _checkout(rig, MEMBER_ID, "/beta/a"))
    with rig.store.write() as transaction:
        remove_member(transaction, OTHER_MEMBER_ID, NOW)

    assert [item.path for item in _to_read(rig).checkouts] == ["/work/a"]

    with rig.store.write() as transaction:
        delete_checkouts_of_member(transaction, MEMBER_ID)
    assert _to_read(rig).checkouts == ()


# --- machine_rules ----------------------------------------------------------------


def test_the_current_claims_rules_are_stored_once(rig: Rig) -> None:
    _claim(rig, "first")

    assert _send(rig, "first", _document()) is STORED

    (stored,) = _stored(rig)
    assert parse_stored_rules(stored.document) == _document()
    assert (stored.machine, stored.reported_at) == ("local", rig.now)
    with rig.store.read() as transaction:
        assert rules_claim_of(transaction, rig.local.machine_id) is None
    rig.advance(timedelta(seconds=1))
    assert _send(rig, "first", _document("OTHER.md")) is SUPERSEDED
    assert _stored(rig) == (stored,)


def test_a_late_command_replaces_nothing_newer(rig: Rig) -> None:
    _claim(rig, "old")
    rig.advance(INTERVAL)
    _claim(rig, "new")

    assert _send(rig, "old", _document("OLD.md")) is SUPERSEDED
    assert _stored(rig) == ()
    assert _send(rig, "new", _document("NEW.md")) is STORED
    stored = _stored(rig)
    assert _send(rig, "old", _document("OLD.md")) is SUPERSEDED
    assert _stored(rig) == stored


def test_a_machine_with_no_checkouts_stores_an_empty_report(rig: Rig) -> None:
    _claim(rig, "first")

    assert _send(rig, "first", gathered()) is STORED

    (stored,) = _stored(rig)
    assert parse_stored_rules(stored.document) == RulesDocument()


# --- through the hub --------------------------------------------------------------


def _hub_with_a_report(root: Path) -> HubRig:
    """A hub where ``alpha`` stored a report under one claim and holds the next."""
    hub = build_rig(root)
    _hub_claim(hub, "one", hub.clock())
    document = _document().model_dump(mode="json")
    reply = result_of(hub.call("machine_rules", {"claim_id": "one", **document}))
    assert isinstance(reply, DoneReply), reply
    assert reply.result["outcome"] == "stored"
    _hub_claim(hub, "two", hub.clock())
    return hub


def _hub_claim(hub: HubRig, claim_id: str, now: datetime) -> None:
    alpha = hub.machine(ALPHA_TOKEN)
    assert alpha is not None
    with hub.open_store() as store, store.write() as transaction:
        transaction.execute("UPDATE machines SET report_claimed_at = NULL")
        assert claim_report(transaction, alpha.machine_id, claim_id, now, DUE)


def _too_long() -> dict[str, object]:
    document = _document().model_dump(mode="json")
    document["checkouts"][0]["files"][0]["path"] = "x" * RULES_DOCUMENT_MAX_BYTES
    return document


def _no_offset() -> dict[str, object]:
    document = _document("private-name.md").model_dump(mode="json")
    document["checkouts"][0]["files"][0]["changed_at"] = "2026-12-12T10:00:00"
    return document


@pytest.mark.parametrize("document", [_too_long(), _no_offset()])
def test_a_document_the_hub_refuses_leaves_the_last_report(
    tmp_path: Path, document: dict[str, object]
) -> None:
    hub = _hub_with_a_report(tmp_path)
    before = hub.rows("SELECT * FROM machine_rules")

    refused = result_of(
        hub.call("machine_rules", {"claim_id": "two", **document}, call_id="call-2")
    )

    assert isinstance(refused, RefusedReply), refused
    assert refused.code is RefusalCode.MALFORMED_CALL
    assert "machine_rules" in refused.message
    assert "private-name" not in refused.message
    assert len(before) == 1
    assert hub.rows("SELECT * FROM machine_rules") == before


# --- from the gather to the store -------------------------------------------------

#: As many files with names this long do not fit in one report.
MANY = RULES_DOCUMENT_MAX_BYTES // 200


def _many_files_in(directory: str) -> Any:
    """A machine where ``rules/`` holds ``MANY`` files in ``directory`` and one
    elsewhere."""

    def run(argv: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        count = MANY if str(options["cwd"]) == directory else 1
        reply = _git_reply(argv, count)
        return subprocess.CompletedProcess(argv, 0, reply, "")

    return run


def _git_reply(argv: list[str], count: int) -> str:
    match argv[1:]:
        case ["config", *_]:
            return '{"value": ""}'
        case ["log", "-1", "--format=%H", _]:
            return "c1\n"
        case ["log", "-1", "--format=%cI", *_]:
            return f"{CHANGED}\n"
        case ["ls-tree", *_]:
            return "rules/any\n"
        case ["show", named] if named.endswith(":rules"):
            names = (f"{number:06d}{'n' * 200}.md" for number in range(count))
            return "tree c1:rules\n\n" + "\n".join(names) + "\n"
        case _:
            return "x"


def test_a_checkout_with_more_files_than_fit_does_not_stop_the_report(
    rig: Rig,
) -> None:
    _member(rig, "own", RulesFrom.NAMED, "rules/*.md")
    _checkout(rig, "own", "/work/many")
    _checkout(rig, "own", "/work/few")
    _claim(rig, "first")
    asked = _to_read(rig)

    document = gathered(*asked.checkouts, run=_many_files_in("/work/many"))

    assert _send(rig, "first", document) is STORED
    (stored,) = _stored(rig)
    read = parse_stored_rules(stored.document)
    assert isinstance(read, RulesDocument)
    many, few = read.checkouts
    assert (many.problem, many.files) == (TOO_LARGE_REASON, ())
    assert (few.problem, len(few.files)) == (None, 1)
