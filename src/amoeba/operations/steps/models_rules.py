"""The models of the two steps that report a machine's rules files (slice 385, D3).

``rules_to_read`` tells the machine what to read, because its members' entries and the
config's defaults are the hub's. ``machine_rules`` stores what it read.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Final, Self

from pydantic import ConfigDict, model_validator

from amoeba.operations.rules_document import (
    CheckoutRules,
    RulesCheckout,
    RulesDocument,
)
from amoeba.operations.steps.model_base import Step, StepModel


class RulesToReadRequest(StepModel):
    """No fields: the machine is the caller."""


class RulesToReadReply(StepModel):
    #: The hub's limit on the text an answering run is sent, which the read stops at.
    passages_max_chars: int
    #: The calling machine's checkouts, each with its member's rules entries.
    checkouts: tuple[RulesCheckout, ...]


class MachineRulesRequest(StepModel):
    """The claim the rules were read under, and the checkouts of a
    :class:`RulesDocument`. A refused document's error quotes no input."""

    model_config = ConfigDict(hide_input_in_errors=True)

    claim_id: str
    checkouts: tuple[CheckoutRules, ...]

    @model_validator(mode="after")
    def _is_a_rules_document(self) -> Self:
        self.document()
        return self

    def document(self) -> RulesDocument:
        """The document the hub stores.

        Raises:
            ValidationError: It is over ``RULES_DOCUMENT_MAX_BYTES``.
        """
        return RulesDocument(checkouts=self.checkouts)


class MachineRulesOutcome(StrEnum):
    """Whether the rules were taken."""

    STORED = "stored"
    #: They are stored already, or a newer claim came first.
    SUPERSEDED = "superseded"


class MachineRulesReply(StepModel):
    outcome: MachineRulesOutcome


RULES_TO_READ: Final = Step(
    "rules_to_read",
    RulesToReadRequest,
    RulesToReadReply,
    writes=False,
    keeps_result=False,
    needs_config=True,
)

#: Keeps no result: a repeat is ``superseded``, which is harmless.
MACHINE_RULES: Final = Step(
    "machine_rules",
    MachineRulesRequest,
    MachineRulesReply,
    writes=True,
    keeps_result=False,
    needs_config=False,
)
