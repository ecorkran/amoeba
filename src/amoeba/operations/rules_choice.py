"""Which rules entries a member's checkouts are read by (D7)."""

from __future__ import annotations

from amoeba.config.setting_types import RulesChoice
from amoeba.config.user_config import UserConfig
from amoeba.store.models import MemberSettings
from amoeba.store.vocabulary import RulesFrom


def rules_choice(member: MemberSettings, config: UserConfig) -> RulesChoice:
    """The member's rules: its own entries, or the config's current default (D7).

    The default is read here, at answering time, so a config edit changes every
    member that is on it.
    """
    if member.rules_from is RulesFrom.CONFIG_DEFAULT:
        return RulesChoice(entries=config.default_rules_paths, optional=True)
    return RulesChoice(entries=member.rules_paths, optional=False)
