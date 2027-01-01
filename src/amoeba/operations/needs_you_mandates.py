"""What ``needs_you`` says of the mandate that waits for a case (slice 325, D7, D9)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from amoeba.operations.mandate_view import step_view
from amoeba.operations.needs_you_models import NeedsYouMandate
from amoeba.operations.shown_commands import carry_on_again_command
from amoeba.store.mandate_steps import last_step
from amoeba.store.mandate_values import HoldReason

if TYPE_CHECKING:
    from amoeba.store.mandate_rows import Mandate
    from amoeba.store.store import Transaction


def mandate_shown(transaction: Transaction, mandate: Mandate) -> NeedsYouMandate:
    step = last_step(transaction, mandate.mandate_id)
    return NeedsYouMandate(
        mandate=mandate.mandate_id,
        initiative=mandate.terms.initiative,
        step=None if step is None else step_view(step),
        steps_left=mandate.steps_left,
    )


def start_again_commands(mandate: Mandate | None) -> tuple[str, ...]:
    """What starts the session again that a held mandate waits for; none for any other
    hold. It runs on the mandate's machine."""
    if mandate is None or mandate.hold_reason is not HoldReason.SESSION_ENDED:
        return ()
    terms = mandate.terms
    return (
        carry_on_again_command(
            terms.directory, terms.conversation_id, terms.initiative
        ),
    )
