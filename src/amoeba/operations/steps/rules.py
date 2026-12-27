"""``rules_to_read`` and ``machine_rules``: a machine's rules files (slice 385, D3).

The rules are taken only while the claim they were read under is still the machine's
``rules_claim_id``, which only storing them clears. So a late command replaces nothing
newer, and runs stored meanwhile do not turn the rules away.
"""

from __future__ import annotations

from amoeba.operations.member_answering import rules_choice
from amoeba.operations.rules_document import RulesCheckout
from amoeba.operations.steps.context import StepContext
from amoeba.operations.steps.models_rules import (
    MachineRulesOutcome,
    MachineRulesReply,
    MachineRulesRequest,
    RulesToReadReply,
    RulesToReadRequest,
)
from amoeba.store.checkouts import checkouts_on_machine
from amoeba.store.machine_rules import put_machine_rules, rules_claim_of
from amoeba.store.machines import acting_machine_id
from amoeba.store.programs import get_member


def rules_to_read(
    context: StepContext, request: RulesToReadRequest
) -> RulesToReadReply:
    """The acting machine's checkouts of active members, the one added first first."""
    del request  # no fields
    config = context.require_config()
    transaction = context.transaction
    checkouts: list[RulesCheckout] = []
    for checkout in checkouts_on_machine(transaction, acting_machine_id(transaction)):
        member = get_member(transaction, checkout.member_id)
        if member is None:
            continue  # its member was removed: nothing reads rules for it
        rules = rules_choice(member.settings, config)
        checkouts.append(
            RulesCheckout(
                checkout_id=checkout.checkout_id,
                path=checkout.path,
                cf_project_id=checkout.cf_project_id,
                entries=rules.entries,
                optional=rules.optional,
            )
        )
    return RulesToReadReply(
        passages_max_chars=config.passages_max_chars, checkouts=tuple(checkouts)
    )


def machine_rules(
    context: StepContext, request: MachineRulesRequest
) -> MachineRulesReply:
    transaction = context.transaction
    claim = rules_claim_of(transaction, acting_machine_id(transaction))
    if claim is None or claim != request.claim_id:
        return MachineRulesReply(outcome=MachineRulesOutcome.SUPERSEDED)
    put_machine_rules(transaction, request.document().model_dump_json(), context.now)
    return MachineRulesReply(outcome=MachineRulesOutcome.STORED)
