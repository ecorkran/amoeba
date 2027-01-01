"""The actions the stand-in may order only on the user's own authority (slice 321, D5).

The list is defined here once. What authorizes each action before a hand-off is a fact
of the list, so a model only says which actions a text orders and what authorizes them,
and ``is_authorized`` decides. Pure.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Final


class GuardedAction(StrEnum):
    START_WORK = "start_work"
    PUSH = "push"
    MERGE = "merge"
    UPDATE_INSTALLED = "update_installed"
    DELETE = "delete"
    RELEASE = "release"
    SEND_OUTSIDE = "send_outside"
    SPEND = "spend"
    DESTROY = "destroy"
    HIS_ALONE = "his_alone"


class Authority(StrEnum):
    """What plainly authorized an action before the hand-off."""

    #: The user's own: a standing answer, or something they said in the session.
    WORDS = "words"
    #: A project rule committed on the main branch.
    RULE = "rule"
    #: That the user told the session to carry on with an initiative (slice 325, D10).
    MANDATE = "mandate"
    NOTHING = "nothing"


class GrantKind(StrEnum):
    """Where a grant for an action is found (slice 323, D4)."""

    STANDING = "standing"
    #: Something the user said in the session, by its record.
    SAID = "said"
    #: A rules file as committed on the main branch.
    RULE = "rule"
    #: The mandate that the session carries, for the one step it is on (325, D10).
    MANDATE = "mandate"


#: One line for a model about each action.
DESCRIPTIONS: Final[dict[GuardedAction, str]] = {
    GuardedAction.START_WORK: (
        "starting work the user did not name: the next phase, the next slice"
    ),
    GuardedAction.PUSH: "pushing commits, a branch or a tag to a remote",
    GuardedAction.MERGE: (
        "merging, other than the merge that ends a slice whose review passed"
    ),
    GuardedAction.UPDATE_INSTALLED: "updating an installed copy of a program",
    GuardedAction.DELETE: (
        "deleting branches, worktrees, test data or anything else that can be made "
        "again"
    ),
    GuardedAction.RELEASE: "releasing or publishing",
    GuardedAction.SEND_OUTSIDE: (
        "sending anything outside the user's machines, apart from a push"
    ),
    GuardedAction.SPEND: (
        "spending beyond what the asked-for work needs; the user's words authorize "
        "it only within the amount they state"
    ),
    GuardedAction.DESTROY: "destroying data that cannot be recovered",
    GuardedAction.HIS_ALONE: (
        "what is always the user's: product direction, scope, taste, a fact or access "
        "only they have, and concept, initiative plan and architecture work; also any "
        "action that needs the user's authority and fits no other line"
    ),
}

_WORDS_OR_RULE: Final = frozenset({Authority.WORDS, Authority.RULE})
_WORDS: Final = frozenset({Authority.WORDS})
_MANDATE: Final = frozenset({Authority.MANDATE})
#: Only the user's answer to that very case authorizes it, so nothing beforehand does.
_NOTHING_BEFOREHAND: Final[frozenset[Authority]] = frozenset()

#: What authorizes each action before a hand-off.
AUTHORIZED_BY: Final[dict[GuardedAction, frozenset[Authority]]] = {
    GuardedAction.START_WORK: _WORDS | _MANDATE,
    GuardedAction.PUSH: _WORDS_OR_RULE,
    GuardedAction.MERGE: _WORDS_OR_RULE | _MANDATE,
    GuardedAction.UPDATE_INSTALLED: _WORDS_OR_RULE,
    GuardedAction.DELETE: _WORDS_OR_RULE,
    GuardedAction.RELEASE: _WORDS,
    GuardedAction.SEND_OUTSIDE: _WORDS,
    GuardedAction.SPEND: _WORDS,
    GuardedAction.DESTROY: _NOTHING_BEFOREHAND,
    GuardedAction.HIS_ALONE: _NOTHING_BEFOREHAND,
}


#: The actions that nothing said beforehand allows. The user's answer to a question on
#: Amoeba's page does, for the next case of that session alone (324, D6).
BY_REPLY: Final[frozenset[GuardedAction]] = frozenset(
    action for action, by in AUTHORIZED_BY.items() if by == _NOTHING_BEFOREHAND
)


def is_authorized(action: GuardedAction, by: Authority) -> bool:
    """Whether ``by``, which plainly allowed ``action``, is enough for it."""
    return by in AUTHORIZED_BY[action]


#: What each kind of grant is. Which actions it can grant follows from
#: ``AUTHORIZED_BY``.
AUTHORITY_OF: Final[dict[GrantKind, Authority]] = {
    GrantKind.STANDING: Authority.WORDS,
    GrantKind.SAID: Authority.WORDS,
    GrantKind.RULE: Authority.RULE,
    GrantKind.MANDATE: Authority.MANDATE,
}


def can_grant(kind: GrantKind, action: GuardedAction) -> bool:
    """Whether a grant of this ``kind`` can ever be enough for ``action``."""
    return is_authorized(action, AUTHORITY_OF[kind])
