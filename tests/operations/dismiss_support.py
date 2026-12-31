"""``dismiss`` as a terminal calls it, for tests (slice 324)."""

from __future__ import annotations

from datetime import datetime

from user_configs import user_config

from amoeba.operations.dismiss import DismissResult, dismiss
from amoeba.store.store import Store
from amoeba.store.vocabulary import Door
from amoeba.wire.times import DOOR_VERSION


def dismiss_from_cli(store: Store, document: object, now: datetime) -> DismissResult:
    return dismiss(
        store,
        user_config(),
        document,
        clock=lambda: now,
        via=Door.CLI,
        door_version=DOOR_VERSION,
    )
