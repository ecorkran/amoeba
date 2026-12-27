"""What Amoeba knows, in the door load case (slice 385, 12.2): both machines' rules
reports at the size limit, and the five reads the page makes of the registry."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Final

from hub_fixture import FIRST, SECOND, FixtureHub
from report_hold import store_rules_text
from store.decision_support import TRADING, at
from store.seed import insert_checkout, insert_member

from amoeba.operations.list_rules import RulesState
from amoeba.store.checkouts import checkouts_on_machine
from amoeba.store.machines import acting_machine_id
from amoeba.store.store import Store
from load.rules_reports import full_rules_document

_RULES: Final = "rules"
#: What the page asks ``list`` for while this part of it is on screen.
KNOWN_DOCUMENTS: Final[tuple[dict[str, object], ...]] = (
    {"subject": "programs", "all": True},
    {"subject": "members"},
    {"subject": "standing"},
    {"subject": "machines"},
    {"subject": _RULES},
)
KNOWN_READS_PER_CYCLE: Final = len(KNOWN_DOCUMENTS)
#: Members that read rules, each with a checkout on both machines.
MEMBERS_WITH_RULES: Final = 10


def _member_id(number: int) -> str:
    return f"load-known-{number}"


def seed_rules_reports(hub: FixtureHub) -> int:
    """``MEMBERS_WITH_RULES`` members, their checkouts on both machines, and a rules
    report of those checkouts at the size limit from each machine. The hub must be
    stopped, and ``trading`` in its store. Returns how many files the two hold."""
    hub.seed(_seed_members, FIRST)
    files: list[int] = []
    for machine in (FIRST, SECOND):
        hub.seed(lambda store: files.append(_seed_report(store)), machine)
    return sum(files)


def _seed_members(store: Store) -> None:
    with store.write() as transaction:
        for number in range(MEMBERS_WITH_RULES):
            insert_member(
                transaction,
                project_id=_member_id(number),
                program_id=TRADING,
                rules_paths=("CLAUDE.md",),
                authorize_allow=(),
                authorize_deny=(),
                registered_at=at(0),
                updated_at=at(0),
            )


def _seed_report(store: Store) -> int:
    """The acting machine's checkouts and its full report; how many files it holds."""
    members = {_member_id(number) for number in range(MEMBERS_WITH_RULES)}
    with store.write() as transaction:
        for member in sorted(members):
            insert_checkout(
                transaction,
                member_id=member,
                cf_project_id=member,
                path=f"/work/{member}",
                now=at(0),
            )
        held = checkouts_on_machine(transaction, acting_machine_id(transaction))
    document = full_rules_document(
        [checkout.checkout_id for checkout in held if checkout.member_id in members]
    )
    store_rules_text(store, document.model_dump_json(), datetime.now(UTC))
    return sum(len(checkout.files) for checkout in document.checkouts)


def check_known(document: dict[str, object], shown: dict[str, Any], files: int) -> None:
    """``list rules`` gave every file of both reports, so it was the heaviest one."""
    if document["subject"] != _RULES:
        return
    listed = [row for row in shown["rules"] if row["state"] == RulesState.LISTED]
    assert len(listed) == 2 * MEMBERS_WITH_RULES, len(listed)
    assert sum(len(row["files"]) for row in listed) == files
