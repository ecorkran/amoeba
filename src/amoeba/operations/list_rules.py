"""``list rules``: the rules files Amoeba reads in each checkout (slice 385, D1).

The rows start from the checkouts registered now, and each is looked up by its id in
the last report of its own machine (D5). So a checkout that was removed has no row, and
a machine's report can say nothing about another machine's checkout.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from amoeba.operations.list_registry import active_members
from amoeba.operations.rules_document import (
    CheckoutRules,
    RulesDocument,
    RulesFile,
    parse_stored_rules,
)
from amoeba.operations.set_up_models import FrozenModel
from amoeba.store.checkouts import Checkout, checkout_listing
from amoeba.store.machine_rules import all_machine_rules
from amoeba.store.models import Member
from amoeba.store.store import Store
from amoeba.store.vocabulary import RulesFrom


class RulesState(StrEnum):
    """What a row says; the first that fits, in this order."""

    #: The member has no checkout on any machine.
    NO_CHECKOUT = "no_checkout"
    #: The member is set to read no rules.
    NO_RULES = "no_rules"
    #: No report says what is read there for the member's present rules.
    NOT_REPORTED = "not_reported"
    #: ``problem`` says why there is no list.
    UNREADABLE = "unreadable"
    LISTED = "listed"


class RulesRow(FrozenModel):
    """One checkout of an active member, or a member that has none."""

    state: RulesState
    #: Null, with ``machine`` and ``path``, for a member with no checkout.
    checkout_id: int | None = None
    machine: str | None = None
    path: str | None = None
    member_id: str
    member_name: str
    #: When the hub stored the report this row is from; null when it is from none.
    reported_at: datetime | None = None
    #: The branch and the commit read; null when not known.
    target: str | None = None
    commit: str | None = None
    #: In the order they are read.
    files: tuple[RulesFile, ...] = ()
    problem: str | None = None


class RulesView(FrozenModel):
    rules: tuple[RulesRow, ...]


@dataclass(frozen=True)
class _Report:
    """One machine's stored report."""

    reported_at: datetime
    #: The document, or why it cannot be read.
    document: RulesDocument | str

    def read_in(self, checkout_id: int) -> CheckoutRules | None:
        """What was read in the checkout, or ``None`` when the report does not name it.
        A report that cannot be read has its reason for every checkout."""
        if isinstance(self.document, str):
            return CheckoutRules(
                checkout_id=checkout_id,
                target=None,
                commit=None,
                problem=self.document,
            )
        for checkout in self.document.checkouts:
            if checkout.checkout_id == checkout_id:
                return checkout
        return None


def rules_view(store: Store, *, program: str | None) -> RulesView:
    """Every checkout of every active member, in the order of ``list members`` and then
    by when it was added. ``program`` keeps the members in it."""
    with store.read() as transaction:
        reports = {
            stored.machine_id: _Report(
                stored.reported_at, parse_stored_rules(stored.document)
            )
            for stored in all_machine_rules(transaction)
        }
        rows: list[RulesRow] = []
        for member in active_members(transaction, program):
            listing = checkout_listing(transaction, member.project_id)
            if not listing:
                rows.append(
                    RulesRow(
                        state=RulesState.NO_CHECKOUT,
                        member_id=member.project_id,
                        member_name=member.name,
                    )
                )
            rows.extend(
                _row(member, checkout, machine, reports.get(checkout.machine_id))
                for checkout, machine in listing
            )
    return RulesView(rules=tuple(rows))


def _row(
    member: Member, checkout: Checkout, machine: str, report: _Report | None
) -> RulesRow:
    read = None if report is None else report.read_in(checkout.checkout_id)
    state = _state(member, read)
    row = RulesRow(
        state=state,
        checkout_id=checkout.checkout_id,
        machine=machine,
        path=checkout.path,
        member_id=member.project_id,
        member_name=member.name,
    )
    if report is None or read is None or state is RulesState.NOT_REPORTED:
        return row  # nothing in it is from a report
    return row.model_copy(
        update={
            "reported_at": report.reported_at,
            "target": read.target,
            "commit": read.commit,
            # A member that reads no rules now may have had some at its last report.
            "files": read.files if state is RulesState.LISTED else (),
            "problem": read.problem if state is RulesState.UNREADABLE else None,
        }
    )


def _state(member: Member, read: CheckoutRules | None) -> RulesState:
    """The first state that fits a checkout."""
    settings = member.settings
    if settings.rules_from is RulesFrom.NAMED and not settings.rules_paths:
        return RulesState.NO_RULES
    if read is not None and read.problem is not None:
        return RulesState.UNREADABLE
    if read is None or not read.files:
        # In no report, or read while the member had no rules, which it has now.
        return RulesState.NOT_REPORTED
    return RulesState.LISTED
