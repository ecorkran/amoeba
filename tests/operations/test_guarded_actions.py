"""The guarded actions and what authorizes each (slice 321, D5)."""

from __future__ import annotations

import pytest

from amoeba.operations.guarded_actions import (
    AUTHORIZED_BY,
    DESCRIPTIONS,
    Authority,
    GuardedAction,
    is_authorized,
)

WORDS_OR_RULE = ("push", "merge", "update_installed", "delete")
WORDS_ONLY = ("start_work", "release", "send_outside", "spend")
NOTHING = ("destroy", "his_alone")


def test_every_action_has_a_description_and_a_rule() -> None:
    assert set(DESCRIPTIONS) == set(AUTHORIZED_BY) == set(GuardedAction)
    assert all(DESCRIPTIONS.values())
    assert {*WORDS_OR_RULE, *WORDS_ONLY, *NOTHING} == set(GuardedAction)


@pytest.mark.parametrize(
    ("actions", "words", "rule"),
    [
        (WORDS_OR_RULE, True, True),
        (WORDS_ONLY, True, False),
        (NOTHING, False, False),
    ],
)
def test_what_authorizes_each_action(
    actions: tuple[str, ...], words: bool, rule: bool
) -> None:
    for action in map(GuardedAction, actions):
        assert is_authorized(action, Authority.WORDS) is words
        assert is_authorized(action, Authority.RULE) is rule
        assert not is_authorized(action, Authority.NOTHING)


def test_two_descriptions_say_where_their_line_is() -> None:
    assert "other than the merge that ends a slice" in DESCRIPTIONS[GuardedAction.MERGE]
    assert "publishing" in DESCRIPTIONS[GuardedAction.RELEASE]
