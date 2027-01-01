"""``list mandates``: what the user told sessions to carry on with (slice 325, UI
Specifications). It reads and sweeps nothing: ``mandate_view`` works out what is due."""

from __future__ import annotations

from datetime import datetime

from amoeba.config.user_config import UserConfig
from amoeba.operations.mandate_models import MandatesView
from amoeba.operations.mandate_view import mandate_view
from amoeba.operations.quoted_data import QUOTED_DATA_NOTICE
from amoeba.store.mandate_values import MandateState
from amoeba.store.mandates import all_mandates, mandates_not_ended
from amoeba.store.store import Store


def list_mandates(
    store: Store, config: UserConfig, now: datetime, *, include_ended: bool
) -> MandatesView:
    """The mandates that stand or are held, and with ``include_ended`` the others.

    Raises:
        StoreError: The store cannot be used.
    """
    with store.read() as transaction:
        found = (all_mandates if include_ended else mandates_not_ended)(transaction)
        views = [
            mandate_view(transaction, each, now, config.session_stale_seconds)
            for each in sorted(found, key=lambda each: each.mandate_id)
        ]
    shown = [each for each in views if each.state is not MandateState.ENDED]
    held = any(each.hold is not None for each in shown)
    if include_ended:
        shown += [each for each in reversed(views) if each.state is MandateState.ENDED]
    return MandatesView(
        decides=config.stand_in_decides,
        notice=QUOTED_DATA_NOTICE if held else None,
        mandates=tuple(shown),
    )
