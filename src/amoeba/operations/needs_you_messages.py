"""The user's messages whose sessions ended first, as entries of ``needs_you`` (slice
386, D6). Reading one writes nothing: its state is the one every read works out."""

from __future__ import annotations

from datetime import datetime

from amoeba.config.user_config import UserConfig
from amoeba.operations.needs_you_members import ShownMembers
from amoeba.operations.needs_you_models import (
    NeedsYouEntry,
    NeedsYouKind,
    NeedsYouPart,
    Stalls,
)
from amoeba.operations.shown_commands import VIEW_SHOWN
from amoeba.operations.user_message_models import user_message_view
from amoeba.store.store import Transaction
from amoeba.store.user_messages import undelivered_messages, undelivered_since


def message_entries(
    transaction: Transaction, config: UserConfig, now: datetime, members: ShownMembers
) -> list[NeedsYouEntry]:
    """Each message that is undelivered at ``now``, recorded as that or not, in the
    order they were sent."""
    entries: list[NeedsYouEntry] = []
    for message in undelivered_messages(transaction, now, config.session_stale_seconds):
        member = members.of(message.member_id)
        entries.append(
            NeedsYouEntry(
                kind=NeedsYouKind.UNDELIVERED_MESSAGE,
                part=NeedsYouPart.DECIDE,
                stalls=Stalls.NONE,
                since=undelivered_since(message),
                member=member.name,
                programs=member.programs,
                machine=message.machine,
                text=None,
                commands=(VIEW_SHOWN,),
                run_on=None,
                message=user_message_view(transaction, message, now),
            )
        )
    return entries
