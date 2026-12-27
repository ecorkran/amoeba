"""Members, checkouts and stored rules reports for the tests of ``list rules``."""

from __future__ import annotations

from collections.abc import Sequence

from report_hold import store_rules_text
from store.question_support import NOW
from store.seed import insert_checkout, insert_member, insert_program

from amoeba.operations.rules_document import CheckoutRules, RulesDocument, RulesFile
from amoeba.store.machines import ActingMachine
from amoeba.store.programs import get_program
from amoeba.store.vocabulary import RulesFrom
from operations.work_support import Rig, seed_as

CHANGED = "2026-10-02T09:30:00+02:00"
COMMIT = "4f0c21e8b0c1d2e3f405162738495a6b7c8d9e0f"


def add_member(
    rig: Rig,
    name: str,
    *,
    program: str = "zoo",
    rules: Sequence[str] = ("CLAUDE.md",),
    default: bool = False,
) -> None:
    """A member whose id is ``member-<name>``."""
    with rig.store.write() as transaction:
        if get_program(transaction, program) is None:
            insert_program(
                transaction,
                program_id=program,
                concept_member=None,
                concept_path=None,
                registered_at=NOW,
                updated_at=NOW,
            )
        insert_member(
            transaction,
            project_id=f"member-{name}",
            program_id=program,
            rules_paths=tuple(rules),
            authorize_allow=(),
            authorize_deny=(),
            registered_at=NOW,
            updated_at=NOW,
            rules_from=RulesFrom.CONFIG_DEFAULT if default else RulesFrom.NAMED,
            name=name,
        )


def add_checkout(rig: Rig, name: str, machine: ActingMachine | None = None) -> int:
    """A checkout of ``name`` on ``machine`` (``local`` when none); its id."""

    def insert() -> None:
        with rig.store.write() as transaction:
            insert_checkout(
                transaction,
                member_id=f"member-{name}",
                cf_project_id=f"cf-{name}",
                path=f"/work/{name}",
                now=rig.now,
            )

    seed_as(rig, machine or rig.local, insert)
    with rig.store.read() as transaction:
        row = transaction.execute("SELECT max(checkout_id) FROM checkouts").fetchone()
    assert isinstance(row[0], int)
    return row[0]


def files_read(checkout_id: int, *paths: str) -> CheckoutRules:
    """What a report says of a checkout whose rules are ``paths``."""
    return CheckoutRules(
        checkout_id=checkout_id,
        target="main",
        commit=COMMIT,
        files=tuple(
            RulesFile(path=path, chars=1200, changed_at=CHANGED) for path in paths
        ),
    )


def not_read(checkout_id: int, why: str) -> CheckoutRules:
    return CheckoutRules(
        checkout_id=checkout_id, target="main", commit=None, problem=why
    )


def report(
    rig: Rig, *read: CheckoutRules, machine: ActingMachine | None = None
) -> None:
    """``machine``'s rules report, stored at the rig's present time."""
    text = RulesDocument(checkouts=read).model_dump_json()
    report_text(rig, text, machine)


def report_text(rig: Rig, text: str, machine: ActingMachine | None = None) -> None:
    seed_as(
        rig, machine or rig.local, lambda: store_rules_text(rig.store, text, rig.now)
    )
